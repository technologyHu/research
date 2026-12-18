"""Report metadata and legacy readers; keep the document and attribution together."""
from datetime import datetime
import re

import yaml

VIEWS = ("paper", "open-source", "product", "benchmark")
FRONT = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*(?:\r?\n|$)", re.M | re.S)


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate YAML metadata keys")
        return result


def split(text):
    match = FRONT.match(text)
    if not match:
        if text.startswith(("---\n", "---\r\n")):
            raise ValueError("Unterminated YAML front matter")
        return {}, text
    try:
        data = yaml.load(match[1], Loader=UniqueLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML front matter: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Front matter must be a mapping")
    return data, text[match.end():]


def is_report(meta):
    return meta.get("kind") in ("research", "analysis") or "report_id" in meta


def is_current(meta):
    return is_report(meta) and "schema_version" not in meta


def person(value, name):
    if not isinstance(value, dict) or set(value) != {"github", "email"}:
        raise ValueError(f"{name} must contain github and email")
    for key, content in value.items():
        if content is not None and (not isinstance(content, str) or not content.strip() or content != content.strip()):
            raise ValueError(f"Invalid {name}.{key}")
    if value["github"] is not None and not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", value["github"]):
        raise ValueError(f"Invalid {name}.github")
    if value["email"] is not None and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value["email"]):
        raise ValueError(f"Invalid {name}.email")
    return dict(value)


def people(context):
    login = context.get("researcher")
    if not isinstance(login, str) or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", login):
        login = None
    fallback = {"github": login, "email": None}
    created = person(context.get("created_by", context.get("updated_by", fallback)), "created_by")
    updated = person(context.get("updated_by", created), "updated_by")
    return {"created_by": created, "updated_by": updated}


def check_list(values, name):
    if not isinstance(values, list) or any(
        not isinstance(v, str) or not v.strip() or v.strip() != v for v in values
    ) or len(set(values)) != len(values):
        raise ValueError(f"{name} must be a list of distinct nonempty strings")


def check_labels(data):
    for key in ("perspectives", "categories", "related_themes", "source_reports"):
        check_list(data.get(key, []), key)
    views = data.get("perspectives", [])
    if any(v not in VIEWS for v in views) or bool(views) != (data["kind"] == "research"):
        raise ValueError("Research reports require valid perspectives; analysis has none")
    if data.get("theme") in data.get("related_themes", []):
        raise ValueError("Related themes cannot include the primary theme")


def title_of(body):
    title = re.search(r"^#\s+([^\r\n]+)", body, re.M)
    if not title:
        raise ValueError("A report requires a Markdown title")
    return title[1].strip()


def validate(meta, body):
    current = is_current(meta)
    if (not current and meta.get("schema_version") not in (2, 3)) or meta.get("kind") not in ("research", "analysis"):
        raise ValueError("Unknown report schema or kind")
    if current:
        if {"revision", "researcher"} & meta.keys():
            raise ValueError("Current report metadata cannot contain revision or researcher")
        for key in ("created_by", "updated_by"):
            person(meta.get(key), key)
    check_labels(meta)
    if not re.fullmatch("report-[0-9a-f]{32}", str(meta.get("report_id", ""))):
        raise ValueError("Invalid report_id")
    if meta.get("title") != title_of(body):
        raise ValueError("Report title differs from Markdown heading")
    for key in ("theme", "target"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            raise ValueError("Missing " + key)
    if not current and (type(meta.get("revision")) is not int or meta["revision"] < 1):
        raise ValueError("Invalid report revision")
    if meta.get("status") not in ("complete", "partial", "blocked"):
        raise ValueError("Invalid report status")
    created, updated = (datetime.fromisoformat(str(meta.get(k))) for k in ("created_at", "updated_at"))
    if not created.tzinfo or not updated.tzinfo or updated < created:
        raise ValueError("Invalid report timestamps")
    items = meta.get("items")
    if not isinstance(items, list) or not items or any(
        not isinstance(item, dict) or not item.get("id") or not item.get("name") for item in items
    ):
        raise ValueError("Invalid report items")
    if current and any(set(item) != {"id", "name"} for item in items):
        raise ValueError("Current report items must contain only id and name")
    if current or meta["schema_version"] == 3:
        if any(not isinstance(i["id"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", i["id"])
               or not isinstance(i["name"], str) or not i["name"].strip() for i in items):
            raise ValueError("Invalid object ID or name")
        if len({i["id"] for i in items}) != len(items):
            raise ValueError("Duplicate object IDs")


def project(context, body):
    """Publish evidence identity, not the possibly very long list of external URLs."""
    previous, _ = split(body)
    context = {**{key: previous[key] for key in ("perspectives", "categories", "related_themes", "source_reports") if key in previous}, **context}
    required = {"classification", "report_id", "created_at", "updated_at"}
    if not required <= context.keys():
        raise ValueError("Legacy task lacks report identity; restore a dated report task before writing YAML metadata")
    cls = context["classification"]
    view = cls["type"]
    data = dict(kind="analysis" if view == "analysis" else "research",
                report_id=context["report_id"], title=title_of(body),
                theme=cls["theme"], target=cls["target"],
                related_themes=context.get("related_themes", []),
                perspectives=context.get("perspectives", [] if view == "analysis" else [view]),
                categories=context.get("categories", []),
                items=[{"id": item["id"], "name": item["name"]} for item in context["items"]], status=context["completion"],
                created_at=context["created_at"], updated_at=context["updated_at"], **people(context))
    for key in ("source_reports", "core_gaps", "non_core_gaps", "article_gaps",
                "conflicts", "update", "run_id", "workflow", "derived_from", "research_digest"):
        if context.get(key):
            data[key] = context[key]
    local = [url for url in context.get("source_urls", []) if url.startswith("repo:")]
    if local:
        data["source_urls"] = local
    if context.get("delivery", {}).get("extra_files") or context["delivery"]["report"] != "report.md":
        data["delivery"] = context["delivery"]
    validate(data, body)
    return data


def summary(data):
    """Compatibility view used by the task, revision and graph readers."""
    kind = "analysis" if data["kind"] == "analysis" else data["perspectives"][0]
    return {**data, "theme_id": data["theme"], "completion": data["status"],
            "classification": dict(theme=data["theme"], target=data["target"], type=kind),
            "directory_layout": "dated-flat",
            "delivery": data.get("delivery", {"report": "report.md", "extra_files": []})}


def render(context, text):
    from research_update import strip_note
    if not {"classification", "report_id", "created_at", "updated_at"} <= context.keys():
        raise ValueError("Legacy task lacks report identity; restore a dated report task before writing YAML metadata")
    meta, body = split(text)
    if meta and not is_report(meta):
        raise ValueError("Unmanaged front matter: merge it explicitly before syncing")
    if meta and not is_current(meta) and meta.get("schema_version") not in (2, 3):
        raise ValueError("Cannot overwrite an unknown metadata version")
    if meta.get("report_id", context["report_id"]) != context["report_id"]:
        raise ValueError("Report identity changed")
    prefix, rest = strip_note(body)
    body = prefix + rest
    if not meta and rest:
        body = prefix.rstrip("\r\n") + ("\r\n" if "\r\n" in text else "\n") * 2 + rest
    context = {**{key: meta[key] for key in ("created_by", "updated_by", "perspectives", "categories", "related_themes", "source_reports") if key in meta}, **context}
    if "created_by" in meta:
        if context.get("created_by") != meta["created_by"]:
            raise ValueError("Report creator changed")
        context["created_by"] = meta["created_by"]
    data = project(context, body)
    managed = {"delivery", "source_urls", "core_gaps", "non_core_gaps", "article_gaps",
               "conflicts", "update", "derived_from", "source_reports", "researcher", "schema_version", "revision"}
    unexpected = set(meta) - set(data) - managed
    if unexpected:
        raise ValueError(f"Cannot discard unknown metadata keys: {unexpected}")
    header = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=110)
    newline = "\r\n" if "\r\n" in text else "\n"
    return ("---\n" + header + "---\n").replace("\n", newline) + body
