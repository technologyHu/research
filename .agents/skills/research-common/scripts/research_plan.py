"""Shared Markdown reader and theme-local work classifications for plans and reports."""
from pathlib import Path
import re
import unicodedata

from markdown_it import MarkdownIt
import yaml

from report_frontmatter import check_list

MD = MarkdownIt("commonmark").enable("table")
TASK_SECTIONS = {"对象与任务", "调研任务"}


def inline_text(token) -> str:
    if token.children is None:
        return token.content
    return "".join(t.content if t.type not in {"softbreak", "hardbreak"} else " "
                   for t in token.children if t.type in {"text", "code_inline", "softbreak", "hardbreak"})


def work_ids(headers: list[str], row: list[str]) -> list[str]:
    """Read identity columns only; dependency/reference IDs are not owners."""
    identity_fields = {"id", "任务", "工作", "任务id", "工作id", "任务编号", "工作编号",
                       "调研工作id", "调研工作编号", "关联任务", "关联工作", "关联任务id", "关联工作id",
                       "任务/对象id", "工作/对象id"}
    values = []
    for header, value in zip(headers, row):
        normalized = re.sub(r"\s+", "", unicodedata.normalize("NFKC", header)).casefold()
        if normalized in identity_fields:
            values.append(value)
    return list(dict.fromkeys(re.findall(r"\bT\d+\b", " ".join(values))))


def parse_markdown(text: str) -> dict:
    """Read headings, actual Markdown links and tables; ignore links in code/comments."""
    meta = {}
    body = text
    front = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if front:
        value = yaml.safe_load(front.group(1))
        if not isinstance(value, dict):
            raise ValueError("Markdown front matter must be a mapping")
        meta = value
        body = text[front.end():]
    tokens = MD.parse(body)
    body_lines = body.splitlines()
    title, section, tables, links, summaries, paragraphs = "", "", [], [], [], []
    rows, row = [], []
    in_table = False
    headings, table_headers, row_links = [], [], []
    table_order = 0
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            section = inline_text(tokens[i + 1])
            level = int(token.tag[1:])
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, section))
            if token.tag == "h1" and not title:
                title = section
        elif token.type == "html_block":
            match = re.search(r"<!--\s*research-summary\s*\n(.*?)-->", token.content, re.S)
            if match:
                summaries.append(match.group(1))
        elif token.type == "table_open":
            rows = []
            in_table = True
            table_headers = []
            table_order = i
        elif token.type == "tr_open":
            row = []
            row_links = []
        elif token.type == "inline":
            cell_index = len(row)
            if i and tokens[i - 1].type in {"th_open", "td_open"}:
                row.append(inline_text(token))
            elif not in_table and i and tokens[i - 1].type != "heading_open":
                paragraphs.append({"section": section, "sections": [h[1] for h in headings],
                                   "order": i, "text": inline_text(token)})
            children = token.children or []
            for child in children:
                if child.type == "link_open":
                    link = {"href": child.attrGet("href"), "section": section,
                            "sections": [h[1] for h in headings], "inTable": in_table,
                            "field": table_headers[cell_index] if cell_index < len(table_headers) else "",
                            "text": inline_text(token),
                            "context": "\n".join(body_lines[slice(*token.map)]) if token.map else token.content}
                    links.append(link)
                    if in_table:
                        row_links.append(link)
        elif token.type == "tr_close":
            if not table_headers:
                table_headers = list(row)
            else:
                # Bind a report cell to the row's work-ID column, never IDs in
                # a prerequisite/reference column elsewhere on the same row.
                for link in row_links:
                    link["taskIds"] = work_ids(table_headers, row)
            rows.append(row)
        elif token.type == "table_close" and rows:
            tables.append({"section": section, "sections": [h[1] for h in headings],
                           "order": table_order, "headers": rows[0], "rows": rows[1:]})
            in_table = False
    return {"meta": meta, "title": title, "tables": tables, "links": links, "summaries": summaries,
            "paragraphs": paragraphs}


def check_categories(values, vocabulary, source):
    check_list(values, f"{source} 工作分类")
    unknown = [name for name in values if name not in vocabulary]
    if unknown:
        raise ValueError(f"{source} 工作分类未在本主题计划中定义：{'、'.join(unknown)}")


def plan_categories(parsed, source):
    """Read one definition table and task assignments, irrespective of table order."""
    vocabulary, assignments = {}, {}
    definitions = [t for t in parsed["tables"]
                   if "工作分类" in t["headers"] and "判断依据" in t["headers"]
                   and not any("对象" in h for h in t["headers"])]
    if len(definitions) > 1:
        raise ValueError(f"{source} 请将工作分类定义合并到一张表")
    for table in definitions:
        headers = table["headers"]
        for row in table["rows"]:
            name, definition = (row[headers.index(k)].strip() for k in ("工作分类", "判断依据"))
            if name in ("", "—", "-") or not definition or name in vocabulary or re.search("[、,，]", name):
                raise ValueError(f"{source} 工作分类名称重复、含分隔符或缺少定义：{name}")
            vocabulary[name] = definition
    for table in parsed["tables"]:
        if not any(t in TASK_SECTIONS or "对象与任务" in t for t in table["sections"]):
            continue
        headers = [re.sub(r"\s+", "", h).casefold() for h in table["headers"]]
        if "工作分类" not in headers:
            continue
        for row in table["rows"]:
            ids = work_ids(table["headers"], row)
            raw = row[headers.index("工作分类")].strip()
            labels = [] if raw in ("", "—", "-") else [v.strip() for v in re.split("[、,，]", raw)]
            check_categories(labels, vocabulary, f"{source} {' '.join(ids)}")
            if len(ids) != 1 or ids[0] in assignments:
                raise ValueError(f"{source} 工作分类需要唯一的任务编号：{ids}")
            obj = row[headers.index("对象id")].strip() if "对象id" in headers else ""
            if labels and not obj:
                raise ValueError(f"{source} {ids[0]} 已选择分类，缺少对象 ID")
            assignments[ids[0]] = (obj, labels)
    return vocabulary, assignments


def read_categories(workspace, entry):
    root = Path(workspace).resolve()
    path = root.joinpath("research-reports", *entry["path"], "plan.md")
    if not path.is_file():
        return {}, {}
    if path.resolve() != path:
        raise ValueError(f"Unsafe plan path: {path}")
    parsed = parse_markdown(path.read_text(encoding="utf-8-sig"))
    meta = parsed["meta"]
    if meta.get("theme", meta.get("theme_id", entry["id"])) != entry["id"]:
        raise ValueError(f"{path} 主题与目录不一致")
    return plan_categories(parsed, path)


def task_categories(workspace, entry, items, previous, requested, task_id):
    vocabulary, assignments = read_categories(workspace, entry)
    objects = {i["id"] for i in items}
    inherited = []
    if task_id:
        if task_id not in assignments or objects != {assignments[task_id][0]}:
            raise ValueError(f"{entry['id']} 任务 {task_id} 与对象 ID 不匹配或未设置工作分类列")
        inherited = assignments[task_id][1]
    elif previous.get("categories"):
        inherited = previous["categories"]
    elif requested is None:
        for obj in sorted(objects):
            choices = [labels for key, labels in assignments.values() if key == obj]
            if len({frozenset(labels) for labels in choices}) > 1:
                raise ValueError(f"{obj} 对应多个分类不同的任务，请指定 --plan-task 或 --category")
            if choices:
                inherited.extend(name for name in choices[0] if name not in inherited)
    values = requested if requested is not None else inherited
    check_categories(values, vocabulary, entry["id"])
    return values
