"""Shared theme vocabulary and dated report names; no machine-specific paths."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
# Report subjects join slug segments with __; retain legacy -- names unchanged.
# Theme and object IDs stay single slugs.
TARGET = re.compile(r"[a-z0-9]+(?:(?:-{1,2}|__)[a-z0-9]+)*\Z")
DATED = re.compile(r"(?P<base>.+?)(?P<separator>__|-)(?P<stamp>\d{8}-\d{6})\Z")
LOCAL_TIME = timezone(timedelta(hours=8), "Asia/Shanghai")
REGISTRY = "themes.yaml"
LOCAL_REVIEW_LABELS = {
    "complete": "局部复查完成",
    "partial": "局部复查部分完成",
    "blocked": "局部复查受阻",
}


def now():
    return datetime.now(LOCAL_TIME).replace(microsecond=0)


def stamp(value):
    value = datetime.fromisoformat(value) if isinstance(value, str) else value
    if value.tzinfo is None:
        raise ValueError("Report timestamps require a timezone")
    return value.astimezone(LOCAL_TIME).strftime("%Y%m%d-%H%M%S")


def split_name(value):
    match = DATED.fullmatch(value)
    if not match:
        return value, None
    try:
        moment = datetime.strptime(match["stamp"], "%Y%m%d-%H%M%S").replace(tzinfo=LOCAL_TIME)
    except ValueError as error:
        raise ValueError("Invalid report directory timestamp") from error
    return match["base"], moment.isoformat()


def date_separator(value):
    """Preserve existing timestamp boundaries; new report names default to __."""
    match = DATED.fullmatch(value)
    return match["separator"] if match else "__"


def read_registry(workspace, required=True):
    path = Path(workspace) / REGISTRY
    if not path.is_file():
        if not required:
            return {}
        raise ValueError("themes.yaml is required; initialize or register the theme before creating a report")
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError("Theme registry cannot be a linked file")
    text = path.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(text)
    except ValueError:
        try:
            import yaml
        except ImportError as error:
            raise ValueError("Reading themes.yaml requires PyYAML") from error
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            raise ValueError("Invalid themes.yaml: " + str(error)) from error
    return validate_registry(data)


def validate_registry(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("themes"), list):
        raise ValueError("themes.yaml needs schema_version=1 and a themes list")
    entries = {}
    for raw in data["themes"]:
        if not isinstance(raw, dict):
            raise ValueError("Each theme must be a mapping")
        key, slug, name = (raw.get(field) for field in ("id", "slug", "name"))
        if not isinstance(key, str) or not SLUG.fullmatch(key) or key in entries:
            raise ValueError("Theme IDs must be unique English slugs")
        if not isinstance(slug, str) or not SLUG.fullmatch(slug) or not isinstance(name, str) or not name.strip():
            raise ValueError("Each theme needs a slug and display name")
        aliases = raw.get("aliases", [])
        parent = raw.get("parent")
        if parent is not None and (not isinstance(parent, str) or not SLUG.fullmatch(parent)):
            raise ValueError("Theme parent must be a registered ID or null")
        if slug in {"con", "prn", "aux", "nul"} or re.fullmatch(r"(?:com|lpt)[1-9]", slug):
            raise ValueError("Reserved directory name in theme registry")
        if not isinstance(aliases, list) or any(not isinstance(v, str) or not v.strip() for v in aliases):
            raise ValueError("Theme aliases must be nonempty strings")
        entries[key] = {**raw, "parent": raw.get("parent"), "aliases": aliases}
    visiting, completed, paths = set(), set(), {}

    def resolve(key):
        if key in visiting:
            raise ValueError("Theme parent cycle")
        if key in completed:
            return entries[key]
        if key not in entries:
            raise ValueError("Unknown parent theme: " + str(key))
        visiting.add(key)
        entry = entries[key]
        parent = resolve(entry["parent"]) if entry["parent"] is not None else None
        entry["path"] = (parent["path"] if parent else []) + [entry["slug"]]
        entry["names"] = (parent["names"] if parent else []) + [entry["name"]]
        entry["directory"] = "__".join(entry["path"])
        entry["label"] = " / ".join(entry["names"])
        if len(entry["directory"]) > 96 or entry["directory"] in paths:
            raise ValueError("Flattened theme names must be unique and at most 96 characters")
        paths[entry["directory"]] = key
        visiting.remove(key)
        completed.add(key)
        return entry

    aliases = {}
    for key in entries:
        entry = resolve(key)
        for value in [key, entry["directory"], *entry["aliases"]]:
            normalized = normalize_theme(value)
            if normalized in aliases and aliases[normalized] != key:
                raise ValueError("Ambiguous theme name or alias: " + value)
            aliases[normalized] = key
    # Only the registry defines leaf status, including children without files.
    for entry in entries.values():
        entry["children"] = []
    for key, entry in entries.items():
        if entry["parent"] is not None:
            entries[entry["parent"]]["children"].append(key)
    for entry in entries.values():
        entry["is_leaf"] = not entry["children"]
    return entries


def require_research_leaf(entry):
    if not entry["is_leaf"]:
        children = "、".join(entry["children"])
        raise ValueError(f"对象调研的计划和报告仅限叶子主题。{entry['id']} 是父主题，请从子主题继续选择（{children}）。"
                         "跨主题综合分析可以保留在父主题。")


def normalize_theme(value):
    return "__".join(re.sub(r"[\s_]+", "-", part) for part in value.strip().lower().split("__"))


def theme_lookup(entries):
    names = {normalize_theme(name): entry for entry in entries.values()
             for name in (entry["id"], entry["directory"], *entry["aliases"])}
    legacy = {}
    for entry in entries.values():
        legacy.setdefault("-".join(entry["path"]), []).append(entry)
    for name, candidates in legacy.items():
        if len(candidates) == 1:
            names.setdefault(name, candidates[0])
    return names


def theme_entry(workspace, value):
    entries = read_registry(workspace)
    value = normalize_theme(value)
    entry = theme_lookup(entries).get(value)
    if entry is not None:
        return entry
    raise ValueError("Unknown theme; register it in themes.yaml: " + value)


def analysis_subject(base, entry):
    """Return the subject and naming style, preserving legacy analysis names."""
    for theme, separator, legacy in ((entry["directory"], "__", False), ("-".join(entry["path"]), "-", True)):
        if base == theme:
            return entry["directory"], legacy
        if base.startswith(theme + separator) and base[len(theme + separator):]:
            return base[len(theme + separator):], legacy
    raise ValueError("Analysis directory must begin with its registered theme name")


def report_base(kind, theme_slug, target, *, legacy_analysis=False):
    if kind != "analysis":
        return target
    old_theme = theme_slug.replace("__", "-")
    theme = old_theme if legacy_analysis else theme_slug
    if target in {theme_slug, old_theme}:
        return theme
    return theme + ("-" if legacy_analysis else "__") + target


def report_directory(workspace, kind, theme_slug, target, timestamp, *, separator="__", legacy_analysis=False, typed=False):
    if separator not in {"__", "-"}:
        raise ValueError("Report timestamp separator must be __ or legacy -")
    if kind == "analysis":
        theme_slug = theme_entry(workspace, theme_slug)["directory"]
    leaf = report_base(kind, theme_slug, target,
                       legacy_analysis=legacy_analysis) + separator + stamp(timestamp)
    if kind == "analysis":
        return Path(workspace) / "analysis-reports" / leaf
    root = Path(workspace) / "research-reports" / theme_slug
    return (root / kind if typed else root) / leaf


def tree_directory(workspace, kind, entry, target, timestamp, items, separator="__"):
    """Use registered path components only. v1/v2 names stay in report_directory."""
    if separator not in {"__", "-"} or not target or any(c in target for c in "/\\:"):
        raise ValueError("Invalid tree report name")
    if kind != "analysis":
        require_research_leaf(entry)
    group = "analysis-reports" if kind == "analysis" else "research-reports"
    base = target
    if kind != "analysis" and len(items) == 1:
        obj = items[0]["id"]
        if not SLUG.fullmatch(obj):
            raise ValueError("Invalid research object ID")
        if obj != "item-1" and target.isascii() and target != obj and not target.startswith((obj + "__", obj + "-")):
            base = obj + "__" + target
    return Path(workspace).joinpath(group, *entry["path"], base + separator + stamp(timestamp))


def report_metadata_path(report):
    return Path(report).with_suffix(".meta.json")


def uses_tree_layout(outline):
    """Recover layout for old tasks without using a public metadata schema version."""
    if outline.get("report_format") in (2, 3):
        return outline["report_format"] == 3
    try:
        workspace = Path(outline["workspace"])
        output = Path(outline["output_dir"])
        entry = theme_entry(workspace, outline["theme_id"])
        cls = outline["classification"]
        return output == tree_directory(workspace, cls["type"], entry, cls["target"],
                                        outline["updated_at"], outline["items"], date_separator(output.name))
    except (KeyError, ValueError, TypeError):
        return False


def has_generated_report_opening(text):
    """Recognize the compact opening, including its quote paragraph separator."""
    front_matter = re.match(r"\A---[ \t]*\r?\n.*?^---[ \t]*\r?\n", text, re.S | re.M)
    if front_matter:
        text = text[front_matter.end():]
    return bool(re.match(
        r"\A\s*(?:# [^\r\n]+\r?\n\s*)?> 调研状态：[^\r\n]+\r?\n>\r?\n> 采用版本：",
        text,
    ))


def report_summary(path):
    path = Path(path)
    if not path.is_file():
        return {}
    metadata = report_metadata_path(path)
    if metadata.is_symlink() or getattr(metadata, "is_junction", lambda: False)():
        raise ValueError("Report metadata must be a regular file")
    from report_frontmatter import split, summary, validate, is_report
    front, body = split(path.read_text(encoding="utf-8-sig"))
    if is_report(front):
        if metadata.exists():
            raise ValueError("Report has both front matter and legacy metadata")
        validate(front, body)
        return summary(front)
    if metadata.exists():
        value = json.loads(metadata.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Report metadata must be a JSON object")
        return value
    matches = re.findall(r"<!--\s*research-summary\s*\n(.*?)-->", path.read_text(encoding="utf-8-sig"), re.S)
    if len(matches) != 1:
        return {}
    value = json.loads(matches[0])
    return value if isinstance(value, dict) else {}


def initialize_registry(workspace):
    target = Path(workspace) / REGISTRY
    if target.exists():
        raise ValueError("Theme registry already exists")
    data = {"schema_version": 1, "themes": [{"id": "general", "slug": "general", "name": "通用", "parent": None}]}
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"registry": str(target)}


def register_theme(workspace, key, slug, name, parent=None, aliases=()):
    entries = read_registry(workspace)
    if key in entries:
        raise ValueError("Theme already exists; update its stable entry in themes.yaml")
    computed = {"path", "names", "directory", "label", "children", "is_leaf"}
    data = {"schema_version": 1, "themes": [{field: value for field, value in entry.items() if field not in computed}
                                           for entry in entries.values()]}
    data["themes"].append({"id": key, "slug": slug, "name": name, "parent": parent, "aliases": list(aliases)})
    validate_registry(data)
    target = Path(workspace) / REGISTRY
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"registry": str(target), "theme_id": key}
