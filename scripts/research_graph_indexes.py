"""Derive Markdown navigation from the same selected documents as the graph."""
from collections import defaultdict
from pathlib import Path
import posixpath
from urllib.parse import quote

START = "<!-- research-index:start -->"
END = "<!-- research-index:end -->"


def cell(text):
    return str(text).replace("|", "／").replace("\n", " ").replace("[", "").replace("]", "")


def link(source, target, label):
    rel = posixpath.relpath(target, posixpath.dirname(source))
    return f"[{cell(label)}]({quote(rel, safe='/')})"


def managed(root, path, lines):
    file = root / path
    old = file.read_text(encoding="utf-8") if file.is_file() else ""
    content = START + "\n\n" + "\n".join(lines).strip() + "\n\n" + END
    if START not in old and END not in old:
        return (old.rstrip() + "\n\n" if old else "") + content + "\n"
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError(f"Invalid index markers in {path}")
    return old.split(START)[0] + content + old.split(END)[1]


def render_indexes(root: Path, graph: dict) -> dict[str, str]:
    tree = graph.get("themeTree", {})
    reports = sorted(graph["reports"], key=lambda r: (r["updatedAt"], r["id"]), reverse=True)
    plans = {p["theme"]: p["planPath"] for p in graph["themeOverview"] if p["planPath"]}
    tasks = graph.get("planEntries", [])
    labels = graph["types"]
    result = {}
    objects = "docs/indexes/objects.md"
    views = "docs/indexes/perspectives.md"

    def title(key):
        return tree[key]["label"] if key in tree else key

    def view_names(r):
        return "、".join(labels.get(v, v) for v in r["perspectives"])

    def report_table(source, entries):
        if not entries:
            return ["暂无已交付报告。"]
        header = ["| 报告 | 主主题 | 调研视角 | 工作分类 | 状态 | 修订日期 |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for r in entries:
            doc = link(source, r["path"], r["label"])
            cats = cell("、".join(r["categories"])) or "—"
            header.append(f'| {doc} | {cell(title(r["themeId"]))} | {view_names(r)} | {cats} | {r["statusLabel"]} | {r["updatedAt"][:10]} |')
        return header

    by_object = defaultdict(list)
    by_plan = defaultdict(list)
    names = {}
    for r in reports:
        if r["type"] == "analysis":
            continue
        for obj in r["objectIds"]:
            by_object[obj].append(r)
            names.setdefault(obj, r["objectNames"].get(obj) or obj)
    for task in tasks:
        obj = task["objectId"]
        if obj and task["theme"].startswith("research-reports/"):
            by_plan[obj].append(task)
            names.setdefault(obj, task["target"] or obj)
    lines = ["# 研究对象索引", "", f"共 {len(names)} 个对象，其中 {len(by_object)} 个已有调研报告。按对象 ID 汇总跨主题成果。",
             "", link(objects, views, "按调研视角浏览"), "", "## 已有报告", ""]
    for obj in sorted(by_object):
        lines += [f"### {cell(names[obj])}（{cell(obj)}）", "", *report_table(objects, by_object[obj]), ""]
    if not by_object:
        lines += ["暂无已交付报告。", ""]
    if by_plan:
        lines += ["## 计划中的对象", "", "| 对象 | 对象 ID | 主题与任务 | 计划视角 | 工作分类 | 进度 |", "| --- | --- | --- | --- | --- | --- |"]
        for obj in sorted(by_plan):
            for t in by_plan[obj]:
                label = title(t["theme"].split("/", 1)[1]) + " · " + t["taskId"]
                lines.append(f'| {cell(t["target"])} | {cell(obj)} | {link(objects, t["path"], label)} | {cell(t["plannedViews"])} | {cell(t["plannedCategory"]) or "—"} | {t["statusLabel"]} |')
    result[objects] = managed(root, objects, lines)
    lines = ["# 调研视角索引", "", "按报告实际覆盖的视角收录。同一篇报告可在多个视角下查看。",
             "", link(views, objects, "按研究对象浏览")]
    for key in ("paper", "open-source", "product", "benchmark"):
        group = [r for r in reports if key in r["perspectives"]]
        lines += ["", f"## {labels[key]}（{len(group)}）", "", *report_table(views, group)]
    result[views] = managed(root, views, lines)

    # Each parent covers the set of descendant reports, including cross-theme references.
    active = defaultdict(set)
    for theme in plans:
        group, _, key = theme.partition("/")
        if key in tree:
            active[group].add(key)
    for r in reports:
        group = "analysis-reports" if r["type"] == "analysis" else "research-reports"
        active[group].update(k for k in [r["themeId"], *r["relatedThemes"]] if k in tree)
    for group, keys in active.items():
        for key in list(keys):
            while tree[key]["parent"]:
                key = tree[key]["parent"]
                keys.add(key)
        for key in sorted(keys):
            branch = tree[key]["path"]
            path = "/".join([group, *branch, "README.md"])
            children = sorted(k for k in keys if tree[k]["parent"] == key)
            scope = {k for k in keys if tree[k]["path"][:len(branch)] == branch}
            local = [r for r in reports if r["themeId"] in scope]
            related = [r for r in reports if r["themeId"] not in scope and scope.intersection(r["relatedThemes"])]
            lines = ["# " + title(key), ""]
            nav = [link(path, objects, "对象索引"), link(path, views, "视角索引")]
            if tree[key]["parent"]:
                nav.insert(0, link(path, "/".join([group, *branch[:-1], "README.md"]), "上级主题"))
            for prefix, label in (("research-reports", "调研计划"), ("analysis-reports", "分析计划")):
                if plan := plans.get(prefix + "/" + key):
                    nav.insert(0, link(path, plan, label))
            lines += [" · ".join(nav)]
            if children:
                lines += ["", "## 子主题", "", "| 方向 | 已有报告的对象 | 调研报告 | 分析洞察 | 计划任务 |", "| --- | ---: | ---: | ---: | ---: |"]
                for child in children:
                    sub = tree[child]["path"]
                    subset = {k for k in scope if tree[k]["path"][:len(sub)] == sub}
                    rows = [r for r in local if r["themeId"] in subset]
                    research = [r for r in rows if r["type"] != "analysis"]
                    count = len({obj for r in research for obj in r["objectIds"]})
                    total = sum(t["theme"].startswith(group + "/") and t["theme"].split("/")[-1] in subset
                                for t in tasks)
                    plan = plans.get(group + "/" + child)
                    task_link = link(path, plan, f"{total} 项 · 查看计划") if plan else str(total)
                    child_link = link(path, "/".join([group, *sub, "README.md"]), title(child).split(" / ")[-1])
                    lines.append(f"| {child_link} | {count} | {len(research)} | {len(rows)-len(research)} | {task_link} |")
            pending = [t for t in tasks if t["theme"] == group + "/" + key]
            definitions = graph.get("categoryDefinitions", {}).get(group + "/" + key, {})
            if definitions:
                actual = [r for r in local if r["themeId"] == key and r["type"] != "analysis"]
                lines += ["", "## 工作分类", "",
                          f"共 {len(pending)} 项任务、{len(actual)} 篇报告。每类分别统计，同一项工作可归入多类。", "",
                          "| 工作分类 | 计划任务 | 已有报告 | 判断依据 |", "| --- | ---: | ---: | --- |"]
                for name, definition in definitions.items():
                    planned = sum(name in t["plannedCategories"] for t in pending)
                    delivered = sum(name in r["categories"] for r in actual)
                    lines.append(f"| {cell(name)} | {planned} | {delivered} | {cell(definition)} |")
            for analysis, heading in [(False, "调研报告"), (True, "分析洞察")]:
                rows = [r for r in local if (r["type"] == "analysis") == analysis]
                if rows or group.startswith("analysis") == analysis:
                    lines += ["", "## " + heading, "", *report_table(path, rows)]
            if related:
                lines += ["", "## 其他主题的关联成果", "", *report_table(path, related)]
            if len(pending) > 15:
                lines += ["", f"计划共 {len(pending)} 项任务，完整清单及进度见本页顶部的计划链接。"]
            elif pending:
                lines += ["", "## 调研任务" if group == "research-reports" else "## 分析任务", "",
                          "| 编号 | 研究对象 | 计划视角 | 工作分类 | 进度 |", "| --- | --- | --- | --- | --- |"]
                for t in pending:
                    lines.append("| " + " | ".join(cell(t[field] or "—") for field in ("taskId", "target", "plannedViews", "plannedCategory", "statusLabel")) + " |")
            result[path] = managed(root, path, lines)
    return result
