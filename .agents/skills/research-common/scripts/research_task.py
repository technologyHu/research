#!/usr/bin/env python3
"""Create, find and verify owned research workspaces; never recursively delete files."""

import argparse
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

from research_context import delivery_config, digest, light_fingerprint, render_report_note, report_context, report_context_with_inputs, researcher_name
import validate_report
import validate_results
import research_update
import report_frontmatter as front
import research_catalog as catalog
from research_plan import task_categories
import research_articles as articles
from research_paths import MODE, TEMP, LOCAL_LAYOUT, REPORT_ROOTS, checked_paths, delivery_entries, display_paths, encode_outline, relative


def store_root(output_dir=None):
    return Path(output_dir or Path.cwd()).resolve() / ".tmp"


def workspace_key(workspace):
    return hashlib.sha256(os.path.normcase(str(Path(workspace).resolve())).encode("utf-8")).hexdigest()[:16]


def no_links(path, boundary):
    path, boundary = Path(path).absolute(), Path(boundary).absolute()
    if not path.is_relative_to(boundary):
        raise ValueError("Path is outside the research task store")
    for entry in (path, *path.parents):
        if entry.is_symlink() or getattr(entry, "is_junction", lambda: False)():
            raise ValueError(f"Linked task paths are not accepted: {entry}")
        if entry == boundary:
            break


def write_json(path, value):
    value = encode_outline(value, path)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def open_task(work_dir):
    path = Path(work_dir).absolute()
    no_links(path, path.parent)
    for name in ("owner.json", "outline.json"):
        no_links(path / name, path.parent)
        if not (path / name).is_file():
            raise ValueError("Not an owned research task: owner.json and outline.json are required")
    owner = json.loads((path / "owner.json").read_text(encoding="utf-8"))
    outline = validate_results.load_document(path / "outline.json")
    if not isinstance(owner, dict) or not isinstance(outline, dict):
        raise ValueError("Task owner and outline must be mappings")
    if outline.get("workflow") not in {"light", "full"}:
        raise ValueError("Owned task needs a known workflow")
    if owner.get("schema_version") in {2, 3}:
        raw_workspace = owner.get("workspace")
        if not isinstance(raw_workspace, str) or Path(raw_workspace).is_absolute():
            raise ValueError("Task owner needs a project-relative workspace")
        workspace = (path / raw_workspace).resolve()
        if owner["schema_version"] == 3:
            raw_output = owner.get("output_dir")
            if not isinstance(raw_output, str) or Path(raw_output).is_absolute():
                raise ValueError("Task owner needs a relative report directory")
            output = (workspace / raw_output).resolve()
            boundary = store_root(output)
            if outline.get("task_layout") != LOCAL_LAYOUT or Path(outline["output_dir"]) != output:
                raise ValueError("Report-local task does not match its report directory")
        else:
            boundary = workspace / TEMP
        expected = boundary / owner.get("run_id", "")
        no_links(path, workspace)
    elif owner.get("schema_version") == 1:
        workspace = Path(owner.get("workspace", "")).resolve()
        boundary = Path(tempfile.gettempdir()).resolve() / "research"
        expected = boundary / workspace_key(workspace) / owner.get("run_id", "")
        no_links(path, boundary)
        if owner.get("workspace_key") != workspace_key(workspace):
            raise ValueError("Legacy task workspace key does not match")
    else:
        raise ValueError("Unknown task ownership format")
    run_id = owner.get("run_id", "")
    if not isinstance(run_id, str) or not validate_results.ID.fullmatch(run_id):
        raise ValueError("Invalid task run id")
    if path.resolve() != expected or not owner.get("token"):
        raise ValueError("Task ownership marker does not match its directory")
    if outline.get("run_id") != run_id or Path(outline.get("workspace", "")).resolve() != workspace or Path(outline.get("work_dir", "")).resolve() != expected:
        raise ValueError("Outline does not match the owned task")
    for entry in path.rglob("*"):
        if entry.is_symlink() or getattr(entry, "is_junction", lambda: False)() or not entry.resolve().is_relative_to(expected):
            raise ValueError(f"Task contains a linked or escaping entry: {entry}")
    return path, owner, outline


def parse_item(value, default_type):
    key, sep, name = value.partition("=")
    item_id, _, kind = key.partition(":")
    kind = kind or default_type
    if not sep or not name.strip() or not validate_results.ID.fullmatch(item_id) or kind not in validate_results.TYPES:
        raise ValueError("Items use id[:type]=name")
    return {"id": item_id, "name": name.strip(), "type": kind, "version": None, "seed_sources": []}


def parse_fields(values, goal):
    fields = []
    for value in values or [f"overview={goal}"]:
        key, sep, description = value.partition("=")
        if not sep or not validate_results.ID.fullmatch(key) or not description.strip():
            raise ValueError("Fields use id=question")
        if any(field["id"] == key for field in fields):
            raise ValueError(f"Duplicate field: {key}")
        fields.append({"id": key, "description": description.strip(), "core": True})
    return {"schema_version": 2, "fields": fields}


def english_directory(value, label):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an English directory name")
    # Preserve segment boundaries while retaining legacy word normalization.
    value = "__".join(re.sub(r"[\s_]+", "-", segment) for segment in value.strip().lower().split("__"))
    if not catalog.TARGET.fullmatch(value) or len(value) > 64:
        raise ValueError(f"{label} must use an English slug or __ separated slug segments (lowercase letters, digits and single hyphens within each segment), at most 64 characters; legacy -- names remain supported; provide --theme/--target rather than a Chinese research title")
    if value in {"con", "prn", "aux", "nul", "docs", "scripts", "tests", "plans", "reports", "assets", "references", "archive"} or re.fullmatch(r"(?:com|lpt)[1-9]", value):
        raise ValueError(f"Reserved directory name for {label}: {value}")
    return value


def native_directory(value):
    # The caller explicitly declares an official Chinese product/project name;
    # ordinary translated topic titles must still use an English directory.
    if not isinstance(value, str) or not re.search(r"[\u3400-\u9fff]", value) or not re.fullmatch(r"[A-Za-z0-9\u3400-\u9fff]+(?:-[A-Za-z0-9\u3400-\u9fff]+)*", value) or len(value) > 64:
        raise ValueError("--native-target-name must be a Chinese official name without path separators or punctuation")
    return value


@contextmanager
def delivery_lock(output, workspace):
    """Serialize report naming writes, including both ends of a directory move."""
    no_links(output, workspace)
    store = workspace / ".tmp"
    lock = store / ".report-write.lock"
    no_links(lock, workspace)
    created_store = not store.exists()
    store.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as error:
        raise ValueError(f"Research workspace is being claimed for report creation or revision; retry after execution finishes. If execution was interrupted, inspect {lock} before removing its stale lock") from error
    try:
        with os.fdopen(descriptor, "w", encoding="utf8") as stream:
            stream.write(f"pid={os.getpid()}\n")
        yield
    finally:
        lock.unlink()
        if created_store:
            try:
                store.rmdir()  # Only the empty control directory created by this call.
            except OSError:
                pass


def claimed_metadata(output, workspace, outline, implicit):
    """Reuse a delivery identity only when all existing claims agree on its scope."""
    claims = []
    markdown = sorted(output.glob("*.md"))
    for candidate in markdown:
        no_links(candidate, workspace)
        saved = catalog.report_summary(candidate)
        if saved.get("report_id"):
            claims.append(saved)
    for directory in sorted((output / ".tmp").glob("*")):
        if not directory.is_dir() or not any((directory / name).exists() for name in ("owner.json", "outline.json")):
            continue
        no_links(directory, workspace)
        _, _, saved = open_task(directory)
        _, errors = checked_paths(saved)
        if errors:
            raise ValueError("Existing delivery record is invalid: " + "; ".join(errors))
        claims.append(saved)
    if not claims and markdown and implicit:
        raise ValueError("Existing report has no verifiable identity; restore it explicitly with --output")
    expected = outline["classification"]
    metadata = None
    for saved in claims:
        classification = saved.get("classification")
        if (not implicit and outline.get("report_format") in (2, 3) and saved.get("perspectives")
                and expected["type"] in front.VIEWS and isinstance(classification, dict)):
            classification = {**classification, "type": expected["type"]}
        if (classification != expected or saved.get("theme_id") != expected["theme"]
                or delivery_config(saved)["report"] != outline["delivery"]["report"]):
            raise ValueError("Report directory collision: existing delivery has a different type, theme, target or report filename; choose a distinct target or restore the correct report with --output")
        if implicit and sorted((item["id"], item.get("type", classification["type"])) for item in saved.get("items", [])) != sorted(
                (item["id"], item["type"]) for item in outline["items"]):
            raise ValueError("Report directory collision: existing delivery has different objects; use a distinct target or explicitly update the existing report with --output")
        current = {key: saved.get(key) for key in ("report_id", "created_at", "updated_at")}
        if not isinstance(current["report_id"], str) or not re.fullmatch(r"report-[a-f0-9]{32}", current["report_id"]):
            raise ValueError("Report directory has an invalid identity; inspect existing delivery records")
        try:
            created, updated = (datetime.fromisoformat(current[key]) for key in ("created_at", "updated_at"))
            if created.tzinfo is None or updated.tzinfo is None or updated < created:
                raise ValueError("Unordered or naive timestamp")
        except (TypeError, ValueError) as error:
            raise ValueError("Report directory has invalid identity timestamps; inspect existing delivery records") from error
        if metadata is not None and any(current[key] != metadata[key] for key in ("report_id", "created_at")):
            raise ValueError("Report directory contains conflicting identities; inspect all delivery records before continuing")
        # Supplementary report summaries can retain an older revision timestamp.
        if metadata is None or updated > datetime.fromisoformat(metadata["updated_at"]):
            metadata = current
    if metadata is not None:
        creator = next((saved["created_by"] for saved in claims if "created_by" in saved), None)
        if creator is not None:
            metadata["created_by"] = front.person(creator, "created_by")
    return metadata


def create_task(workspace, topic, kind, depth="standard", workflow="auto", items=None, fields=None, output=None, goal=None, extras=None, report="report.md", theme=None, references=None, target=None, native_target_name=None, *, github=None, email=None, researcher=None, perspectives=None, categories=None, related_themes=None, plan_task=None):
    workspace = Path(workspace).resolve()
    if not workspace.is_dir() or not topic.strip() or kind not in validate_results.TYPES or depth not in {"brief", "standard", "detailed"}:
        raise ValueError("An existing workspace, topic, type and valid depth are required")
    parsed = [parse_item(value, kind) for value in items or [f"item-1={topic}"]]
    if len({item["id"] for item in parsed}) != len(parsed):
        raise ValueError("Duplicate item id")
    if workflow == "auto":
        workflow = "light" if depth == "brief" and len(parsed) == 1 else "full"
    if workflow not in {"light", "full"} or (workflow == "light" and (depth != "brief" or len(parsed) != 1)):
        raise ValueError("Light workflow is limited to one brief object")
    kinds = {item["type"] for item in parsed}
    if len(kinds) != 1 or (kind == "analysis") != (kinds == {"analysis"}):
        raise ValueError("Use separate tasks for different object types; analysis tasks contain subjects or questions based on prior reports, not mixed source objects")
    category = next(iter(kinds))
    if theme is not None and (not isinstance(theme, str) or not theme.strip() or any(char in theme for char in "/\\")):
        raise ValueError("Theme must be a registered ID or alias, not a path")
    if target is not None:
        target = english_directory(target, "target")
    if native_target_name is not None:
        native_target_name = native_directory(native_target_name)
    if target is not None and native_target_name is not None:
        raise ValueError("Use --target or --native-target-name, not both")
    implicit = output is None
    output = (workspace / output).resolve() if output else None
    if output and not output.is_relative_to(workspace):
        raise ValueError("output_dir must remain inside the project")
    parts = output.relative_to(workspace).parts if output else ()
    existing_report = bool(output and (output / report).is_file())
    previous = catalog.report_summary(output / report) if existing_report else {}
    if previous.get("perspectives") and perspectives is None and category in previous["perspectives"]:
        perspectives = [category] + [v for v in previous["perspectives"] if v != category]
    researcher = previous.get("researcher") if researcher is None else researcher
    dated_existing = bool(previous.get("report_id") and previous.get("directory_layout") == "dated-flat")
    typed = len(parts) == 4 and parts[0] == "research-reports" and parts[2] == category
    research_shape = len(parts) >= 3 and parts[0] == "research-reports" and category != "analysis"
    nested_analysis = len(parts) >= 3 and parts[0] == "analysis-reports" and category == "analysis"
    analysis_shape = len(parts) == 2 and parts[0] == "analysis-reports" and category == "analysis"
    old_analysis_shape = len(parts) == 4 and parts[0] == "analysis-reports" and parts[2] == "analysis" and category == "analysis"
    if parts and parts[0] in REPORT_ROOTS.values() and not (research_shape or nested_analysis or analysis_shape or (existing_report and old_analysis_shape)):
        raise ValueError("The report root and type must match, including when updating an existing report")
    inferred = parts[1] if research_shape or old_analysis_shape else parts[0] if len(parts) == 3 else "general"
    if research_shape or nested_analysis:
        nested_key = "__".join(parts[1:-1])
        # A registered child (e.g. super-agent/benchmark) can share a legacy type name.
        if not (typed or old_analysis_shape) or (not existing_report and not theme and
                nested_key in catalog.theme_lookup(catalog.read_registry(workspace))):
            inferred = nested_key
    theme_value = theme or previous.get("theme_id") or inferred
    if existing_report and not dated_existing:
        try:
            entry = catalog.theme_entry(workspace, theme_value)
        except ValueError:
            if theme is not None:
                raise
            entry = {"id": theme_value, "directory": theme_value}
    else:
        entry = catalog.theme_entry(workspace, theme_value)
    theme_id, theme_slug = entry["id"], entry["directory"]
    if category != "analysis" and not existing_report:
        catalog.require_research_leaf(entry)
    if dated_existing and previous.get("theme_id") != theme_id:
        raise ValueError("Existing report must retain its registered theme identity")
    canonical_tree = not output or tuple(entry.get("path", ())) == parts[1:-1]
    tree = canonical_tree
    if existing_report:
        saved_layout = {**previous, "workspace": str(workspace), "output_dir": str(output), "theme_id": theme_id}
        tree = (previous.get("schema_version") == 3 or front.is_current(previous) and canonical_tree
                or dated_existing and catalog.uses_tree_layout(saved_layout))
    if tree and existing_report and not items:
        parsed = [parse_item(i["id"] + "=" + i["name"], category) for i in previous["items"]]
    if tree and existing_report and {i["id"] for i in parsed} != {i["id"] for i in previous["items"]}:
        raise ValueError("Existing report belongs to different objects")
    if (research_shape or nested_analysis) and not canonical_tree and not (typed or old_analysis_shape) and len(parts) > 3:
        raise ValueError("Report directory collision: --output must match the registered theme and type")
    if not canonical_tree and (research_shape or old_analysis_shape) and parts[1] != theme_slug:
        if existing_report and parts[1] == "-".join(entry.get("path", [])):
            theme_slug = parts[1]
        elif not (existing_report and not dated_existing and catalog.theme_entry(workspace, parts[1])["id"] == theme_id):
            raise ValueError("--output must match the registered theme")
    metadata = {}
    if existing_report:
        base_target = previous.get("classification", {}).get("target", output.name)
        declared = native_target_name or target
        if declared and declared != base_target:
            raise ValueError("Existing report directory must be reused without changing its target")
        target = base_target
        directory_layout = "dated-flat" if dated_existing else "existing"
        if dated_existing:
            for key in ("report_id", "created_at", "updated_at"):
                metadata[key] = previous[key]
    else:
        base, supplied_time = catalog.split_name(parts[-1]) if parts else (None, None)
        if output and (not (research_shape or nested_analysis or analysis_shape) or supplied_time is None):
            raise ValueError("New output directories require a matching report root and a __YYYYMMDD-HHmmss suffix (legacy -YYYYMMDD-HHmmss is also accepted)")
        legacy_analysis = False
        if analysis_shape:
            base, legacy_analysis = catalog.analysis_subject(base, entry)
        if tree and base and category != "analysis" and len(parsed) == 1:
            base = base.removeprefix(parsed[0]["id"] + "__")
        chosen = native_target_name or target or base
        chosen = chosen or (theme_slug if category == "analysis" else parsed[0]["id"] if items and len(parsed) == 1 else topic)
        if category == "analysis" and chosen in (theme_id, "-".join(entry["path"])):
            chosen = theme_slug
        if tree and category == "analysis" and chosen == theme_slug:
            chosen = entry["slug"]
        target = (theme_slug if category == "analysis" and chosen == theme_slug else
                  native_directory(chosen) if native_target_name else english_directory(chosen, "target"))
        if len(parsed) > 1 and not target.startswith("compare-"):
            target = "compare-" + target
        if len(target) > 64 and not (category == "analysis" and target == theme_slug):
            raise ValueError("target including compare- must not exceed 64 characters")
        moment = supplied_time or catalog.now().isoformat()
        if tree:
            expected = catalog.tree_directory(workspace, category, entry, target, moment, parsed,
                                              catalog.date_separator(output.name) if output else "__")
        else:
            expected = catalog.report_directory(workspace, category, theme_slug, target, moment,
                                            separator=catalog.date_separator(output.name) if output else "__",
                                            legacy_analysis=legacy_analysis, typed=typed)
        if output and output != expected:
            raise ValueError("--output does not match the normalized target and timestamp")
        output = expected
        metadata = {"report_id": "report-" + uuid.uuid4().hex, "created_at": moment, "updated_at": moment}
        directory_layout = "dated-flat"
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dt%H%M%Sz").lower() + "-" + uuid.uuid4().hex[:8]
    path = store_root(output) / run_id
    no_links(path, workspace)
    _, path_errors = checked_paths({"path_mode": MODE, "task_layout": LOCAL_LAYOUT, "workspace": str(workspace), "work_dir": str(path), "output_dir": str(output)})
    if path_errors:
        raise ValueError("; ".join(path_errors))
    delivery = {"report": report, "extra_files": extras or []}
    outline = {
        "schema_version": 2, "path_mode": MODE, "task_layout": LOCAL_LAYOUT, "run_id": run_id, "revision": 1,
        "workspace": str(workspace), "work_dir": str(path), "output_dir": str(output),
        "topic": topic.strip(), "goal": goal or topic.strip(), "object_type": kind,
        "mode": "single" if len(parsed) == 1 else "comparison", "depth": depth,
        "workflow": workflow, "items": parsed, "delivery": delivery,
        "classification": {"type": category, "theme": theme_id, "target": target},
        "directory_layout": directory_layout,
    }
    if directory_layout == "dated-flat":
        outline.update(metadata, theme_id=theme_id, theme_slug=theme_slug,
                       theme_path=entry["path"], theme_name=entry["label"])
    if plan_task and (not tree or category == "analysis"):
        raise ValueError("--plan-task requires a research task in the theme tree")
    if directory_layout == "dated-flat" and (not existing_report or front.is_report(previous)):
        views = perspectives if perspectives is not None else previous.get("perspectives", [] if category == "analysis" else [category])
        if views and views[0] != category:
            raise ValueError("The first perspective must match the primary task type")
        related = previous.get("related_themes", []) if related_themes is None else related_themes
        related = [catalog.theme_entry(workspace, name)["id"] for name in related]
        if tree and category != "analysis":
            categories = task_categories(workspace, entry, parsed, previous, categories, plan_task)
            if plan_task:
                outline["plan_task"] = plan_task
        outline.update(report_format=3 if tree else 2,
                       perspectives=views, related_themes=related,
                       categories=previous.get("categories", []) if categories is None else categories)
        front.check_labels({**outline, "theme": theme_id, "kind": "analysis" if category == "analysis" else "research"})
    elif perspectives or categories or related_themes:
        raise ValueError("Migrate this legacy report before assigning perspectives or categories")
    if researcher is not None:
        outline["researcher"] = researcher_name(researcher)
    previous_people = front.people(previous)
    actor = dict(previous_people["updated_by"])
    if github is not None:
        actor["github"] = researcher_name(github)
    elif researcher is not None:
        actor["github"] = front.people({"researcher": researcher})["updated_by"]["github"]
    if email is not None:
        actor["email"] = email.strip()
    else:
        configured = subprocess.run(["git", "-C", str(workspace), "config", "--get", "user.email"],
                                    capture_output=True, text=True)
        if configured.returncode == 0 and configured.stdout.strip():
            actor["email"] = configured.stdout.strip()
    actor = front.person(actor, "updated_by")
    outline.update(created_by=previous_people["created_by"] if existing_report else dict(actor), updated_by=actor)
    if native_target_name:
        outline["directory_naming"] = {"native_target_name": native_target_name, "exception": "official Chinese name"}
    delivery_config(outline)
    if references:
        outline["reference_articles"] = articles.requirements({"reference_articles": references})
    field_config = parse_fields(fields, outline["goal"])
    _, path_errors = checked_paths(outline)
    if path_errors:
        raise ValueError("; ".join(path_errors))
    with delivery_lock(output, workspace):
        if directory_layout == "dated-flat":
            claimed = claimed_metadata(output, workspace, outline, implicit)
            if claimed is not None:
                outline.update(claimed)
            _, path_errors = checked_paths(outline)
            if path_errors:
                raise ValueError("; ".join(path_errors))
        path.mkdir(parents=True, exist_ok=False)
        write_json(path / "owner.json", {"schema_version": 3, "run_id": run_id, "workspace": relative(workspace, path), "output_dir": relative(output, workspace), "token": uuid.uuid4().hex, "created_at": datetime.now(timezone.utc).isoformat()})
        write_json(path / "outline.json", outline)
        if workflow == "full":
            write_json(path / "fields.json", field_config)
            (path / "results").mkdir()
    return describe_task(path)


def describe_task(work_dir):
    path, owner, outline = open_task(work_dir)
    result = {"run_id": owner["run_id"], "topic": outline["topic"], "workflow": outline["workflow"], "work_dir": str(path), "outline": str(path / "outline.json"), "output_dir": outline["output_dir"], "created_at": owner["created_at"]}
    if outline["workflow"] == "light":
        result.update(notes=str(path / "notes.md"), input_fingerprint=light_fingerprint(outline))
    else:
        result["fields"] = str(validate_results.find_fields(path / "outline.json"))
    result["verification_receipt_present"] = (path / "verified.json").is_file()
    if "classification" in outline:
        result["classification"] = outline["classification"]
    for key in ("report_id", "created_at", "updated_at", "theme_id", "theme_slug", "created_by", "updated_by", "researcher", "perspectives", "categories", "related_themes"):
        if key in outline:
            result[key] = outline[key]
    if outline.get("reference_articles"):
        result["reference_articles"] = articles.requirements(outline)
        result["manifest"] = str(path / "articles.json")
    return result


def list_tasks(workspace, topic=None):
    workspace = Path(workspace).resolve()
    tasks, errors = [], []
    for folder, dirs, _ in os.walk(workspace, followlinks=False):
        folder = Path(folder)
        for name in dirs[:]:
            entry = folder / name
            if name in {".git", ".agents"} or entry.is_symlink() or getattr(entry, "is_junction", lambda: False)():
                dirs.remove(name)
        if ".tmp" in dirs:
            dirs.remove(".tmp")
            temporary = folder / ".tmp"
            candidates = list(temporary.iterdir())
            if folder == workspace and (temporary / "research").is_dir():
                candidates.extend((temporary / "research").iterdir())
            for path in sorted(candidates):
                if not path.is_dir() or not (path / "owner.json").is_file():
                    continue
                try:
                    task = describe_task(path)
                    if Path(open_task(path)[2]["workspace"]).resolve() != workspace:
                        continue
                    if topic is None or topic.casefold() in task["topic"].casefold():
                        tasks.append(task)
                except (OSError, ValueError, TypeError, KeyError) as exc:
                    errors.append({"work_dir": str(path), "error": str(exc)})
    return {"workspace": str(workspace), "tasks": tasks, "errors": errors}


def promote_task(work_dir, fields=None):
    path, _, outline = open_task(work_dir)
    if outline["workflow"] != "light":
        raise ValueError("Task is already full; no files were changed")
    config = parse_fields(fields, outline.get("goal", outline["topic"]))
    if any((path / name).exists() for name in validate_results.FIELD_FILES) or (path / "results").exists():
        raise ValueError("Existing full-workflow files would be overwritten")
    write_json(path / "fields.json", config)
    (path / "results").mkdir()
    outline["workflow"] = "full"
    outline["revision"] += 1
    write_json(path / "outline.json", outline)
    return describe_task(path)


def add_articles(work_dir, urls, required=True):
    path, _, outline = open_task(work_dir)
    outline["reference_articles"] = articles.requirements({"reference_articles": [*outline.get("reference_articles", []), *({"url": url, "required": required} for url in urls)]})
    outline["revision"] += 1
    write_json(path / "outline.json", outline)
    return describe_task(path)


def derive_task(work_dir, *, github=None, email=None):
    """Continue a checked full task in a new run without implying fresh source access."""
    path, _, outline = open_task(work_dir)
    if outline["workflow"] != "full":
        raise ValueError("Derivation needs a full task; promote light notes and check field-level evidence first")
    fields_path = validate_results.find_fields(path / "outline.json")
    article_manifest = articles.load_manifest(outline) if (path / "articles.json").is_file() else None
    article_files = {}
    if article_manifest:
        for record in article_manifest["articles"].values():
            for version in [record, *record.get("previous_versions", [])]:
                names = [version.get("local_path"), *(image.get(field) for image in version.get("images", []) for field in ("path", "body_path"))]
                for name in names:
                    if name:
                        source = articles.local(path, name)
                        if source.is_file():
                            article_files[name] = source.read_bytes()
    inputs = [path / "outline.json", fields_path, *(path / "results" / f"{item['id']}.json" for item in outline["items"]), path / "progress.json", path / "articles.json", *(path / name for name in article_files)]
    source_hashes = {entry: research_update.sha(entry) if entry.is_file() else None for entry in inputs}
    checked = validate_results.validate(path / "outline.json", fields_path)
    if not checked["report_ready"]:
        raise ValueError(f"Source task needs valid, report-ready evidence before derivation: {checked}")
    fields = validate_results.load_document(fields_path)
    field_map = {field["id"]: field for field in fields["fields"]}
    item_map = {item["id"]: item for item in outline["items"]}
    records, originals, sources, migrated = {}, {}, {}, 0
    for item in outline["items"]:
        source_path = path / "results" / f"{item['id']}.json"
        originals[item["id"]] = source_hashes[source_path]
        data = validate_results.load_document(source_path)
        selected = validate_results.applicable_fields(field_map, item["id"], item.get("type", outline["object_type"]), item_map, outline.get("perspectives"))
        for field_id in sorted(selected):
            field = field_map[field_id]
            record = data["fields"][field_id]
            canonical = validate_results.input_fingerprint(outline, item, field)
            if record["input_fingerprint"] != canonical:
                # Source validation checked the legacy fingerprint against the same question.
                # This converts its format, not its facts or source access dates.
                record["input_fingerprint"] = canonical
                migrated += 1
        records[item["id"]] = data
        for source in data["sources"]:
            entry = {key: source.get(key) for key in ("title", "url", "accessed_at")}
            sources[(entry["url"], entry["accessed_at"])] = entry
    progress = (path / "progress.json").read_bytes() if source_hashes[path / "progress.json"] is not None else None
    if any((research_update.sha(entry) if entry.is_file() else None) != expected for entry, expected in source_hashes.items()):
        raise ValueError("Source research changed during derivation; inspect concurrent edits before retrying")
    job = create_task(outline["workspace"], outline["topic"], outline["object_type"], outline["depth"], "full",
                      [f"{item['id']}:{item.get('type', outline['object_type'])}={item['name']}" for item in outline["items"]],
                      [f"{field['id']}={field['description']}" for field in fields["fields"]],
                      outline["output_dir"], outline.get("goal"), delivery_config(outline)["extra_files"], delivery_config(outline)["report"],
                      github=github, email=email)
    child = Path(job["work_dir"])
    inherited = {key: value for key, value in outline.items() if key not in {"update", "derived_from"}}
    inherited.update(path_mode=MODE, task_layout=LOCAL_LAYOUT, run_id=job["run_id"], work_dir=str(child), revision=1)
    inherited.update(created_by=job["created_by"], updated_by=job["updated_by"])
    inherited.pop("report_revision", None)
    inherited["derived_from"] = {"run_id": outline["run_id"], "work_dir": str(path), "outline_sha256": source_hashes[path / "outline.json"],
                                 "fields_sha256": source_hashes[fields_path], "result_sha256": originals,
                                 "canonicalized_fingerprints": migrated, "sources": list(sources.values())}
    write_json(child / "outline.json", inherited)
    write_json(child / "fields.json", fields)
    for key, data in records.items():
        write_json(child / "results" / f"{key}.json", data)
    if progress is not None:
        (child / "progress.json").write_bytes(progress)
    if article_manifest:
        article_manifest["run_id"] = job["run_id"]
        for name, content in article_files.items():
            target = articles.local(child, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        articles.save_manifest(inherited, article_manifest)
    return describe_task(child)


def output_hashes(root):
    root = Path(root).resolve()
    hashes = {}
    for path in delivery_entries(root):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)() or not path.resolve().is_relative_to(root):
            raise ValueError("Cannot seal linked output files")
        if path.is_file():
            hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def begin_update(work_dir, sections=None, added=None, allow_files=None, baseline_date=None, baseline_version=None):
    path, _, outline = open_task(work_dir)
    if "update" in outline:
        raise ValueError("Task already has an update scope; create a fresh task to change it")
    report = Path(outline["output_dir"]) / delivery_config(outline)["report"]
    no_links(report, Path(outline["output_dir"]))
    outline["update"] = research_update.capture(path, report, sections, added, allow_files, baseline_date, baseline_version)
    outline["revision"] += 1
    write_json(path / "outline.json", outline)
    return describe_task(path)


def apply_update(work_dir, replacements):
    path, _, outline = open_task(work_dir)
    report = Path(outline["output_dir"]) / delivery_config(outline)["report"]
    no_links(report, Path(outline["output_dir"]))
    previous = research_update.sha(report)
    context = report_context(path / "outline.json")
    report, content = research_update.compose_update(outline, replacements, render_report_note(context))
    replace_report(path, outline, report, content, previous, context)
    return {"updated": True, "report": str(report), "scope": outline["update"]["sections"] + outline["update"]["added_sections"], "note": "Run verify after reviewing the updated prose and citations."}


def replace_report(path, outline, report, content, previous, context, *, locked=False):
    """Write the checked Markdown and its metadata without losing a concurrent edit."""
    from research_revision import write_atomic, move_directory
    root = Path(outline["output_dir"])
    metadata = catalog.report_metadata_path(report)
    with nullcontext() if locked else delivery_lock(root, Path(outline["workspace"])):
        no_links(report, root)
        no_links(metadata, root)
        if research_update.sha(report) != previous:
            raise ValueError("Report changed while composing the update; inspect concurrent edits before retrying")
        original = report.read_bytes()
        old_metadata = metadata.read_bytes() if metadata.exists() else None
        if old_metadata is not None:
            original_meta, _ = front.split(original.decode("utf-8-sig"))
            if front.is_report(original_meta):
                raise ValueError("Remove the duplicate sidecar only after checking its contents")
            saved = catalog.report_summary(report)
            if any(saved.get(key) not in (None, context.get(key)) for key in ("report_id", "created_at")):
                raise ValueError("Legacy sidecar belongs to a different report identity")
        content = front.render(context, content.lstrip("\ufeff"))
        changed = content.encode("utf-8") != original
        metadata_changed = old_metadata is not None
        if not changed and not metadata_changed:
            return False
        scratch = report.parent
        if outline.get("path_mode") == MODE:
            scratch = path / "scratch" if changed else path
        scratch.mkdir(exist_ok=True)
        backup = None
        try:
            if changed:
                if research_update.sha(report) != previous:
                    raise ValueError("Report changed while composing the update; inspect concurrent edits before retrying")
                write_atomic(report, content.encode("utf-8"), staging_dir=scratch)
            if metadata_changed:
                if metadata.read_bytes() != old_metadata:
                    raise ValueError("Legacy metadata changed during migration")
                backup = path / "scratch" / "legacy-metadata" / (uuid.uuid4().hex + "-" + metadata.name)
                move_directory(metadata, backup, Path(outline["workspace"]))
        except Exception:
            if changed and report.read_bytes() != original:
                write_atomic(report, original, staging_dir=scratch)
            if backup is not None and backup.is_file() and not metadata.exists():
                move_directory(backup, metadata, Path(outline["workspace"]))
            raise
        return changed or metadata_changed


def sync_report_note(work_dir):
    path, _, outline = open_task(work_dir)
    root = Path(outline["output_dir"])
    report = root / delivery_config(outline)["report"]
    no_links(report, root)
    previous = research_update.sha(report)
    raw = report.read_bytes()
    original = raw.decode("utf-8-sig")
    context = report_context(path / "outline.json")
    content = original
    errors = research_update.check_update(outline, content)
    if errors:
        raise ValueError("; ".join(errors))
    bom = "\ufeff" if raw.startswith(b"\xef\xbb\xbf") else ""
    changed = replace_report(path, outline, report, bom + content, previous, context)
    return {"updated": changed, "report": str(report), "note": "The opening and its metadata were synchronized; run verify before delivery."}


def verify_task(work_dir):
    path, _, outline = open_task(work_dir)
    check = validate_report.validate(outline["output_dir"], outline_path=path / "outline.json")
    if not check["valid"]:
        raise ValueError(f"Delivery verification failed: {check['errors']}")
    context = report_context(path / "outline.json")
    receipt = {"run_id": outline["run_id"], "completion": context["completion"], "research_digest": context["research_digest"], "output_dir": outline["output_dir"], "files": output_hashes(outline["output_dir"])}
    stored = display_paths(receipt, outline["workspace"]) if outline.get("path_mode") == MODE else receipt
    write_json(path / "verified.json", stored)
    return {"verified": True, **receipt}


def verified_delivery(path, outline):
    """Require the task's current research and delivered files to match its receipt."""
    receipt = json.loads((path / "verified.json").read_text(encoding="utf-8"))
    if not isinstance(receipt, dict):
        raise ValueError("Verification receipt must be a JSON object")
    if outline.get("path_mode") == MODE and isinstance(receipt.get("output_dir"), str):
        receipt["output_dir"] = str((Path(outline["workspace"]) / receipt["output_dir"]).resolve())
    context = report_context(path / "outline.json")
    check = validate_report.validate(outline["output_dir"], outline_path=path / "outline.json")
    if not check["valid"] or receipt.get("run_id") != outline["run_id"] or receipt.get("research_digest") != context["research_digest"] or receipt.get("output_dir") != outline["output_dir"] or receipt.get("files") != output_hashes(outline["output_dir"]):
        raise ValueError("Research or delivered files changed since verification; verify again")
    return receipt, context


def cleanup_identity(outline):
    """Supersession is limited to owned, dated runs of the same local report."""
    _, errors = checked_paths(outline)
    if errors:
        raise ValueError("; ".join(errors))
    if outline.get("directory_layout") != "dated-flat" or outline.get("task_layout") != LOCAL_LAYOUT:
        raise ValueError("Superseded cleanup requires dated report-local tasks with a stable report identity")
    return {key: outline[key] for key in ("workspace", "output_dir", "report_id", "created_at", "theme_id", "classification")} | {
        "report": delivery_config(outline)["report"],
    }


def run_time(run_id):
    if not re.fullmatch(r"\d{8}t\d{6}z-[a-f0-9]{8}", run_id):
        raise ValueError("Superseded cleanup needs a timestamped run ID")
    return datetime.strptime(run_id.split("-")[0], "%Y%m%dt%H%M%Sz").replace(tzinfo=timezone.utc)


def historical_receipt(path, outline):
    """Check old evidence without comparing an obsolete report to the current delivery.

    stamp-report only rewrites project paths and updated_at in sibling inputs.
    Reverse those changes in memory, then require the original receipt's digest.
    Other evidence/scope edits remain an error; no historic receipt is refreshed.
    """
    from research_revision import project_strings

    receipt = json.loads((path / "verified.json").read_text(encoding="utf-8"))
    context, inputs = report_context_with_inputs(path / "outline.json")
    if (not isinstance(receipt, dict) or receipt.get("run_id") != outline["run_id"]
            or receipt.get("completion") not in {"complete", "partial"}
            or receipt["completion"] != context["completion"]):
        raise ValueError("Old task needs its own completed or partial verification receipt")
    files = receipt.get("files")
    report = delivery_config(outline)["report"]
    if (not isinstance(files, dict) or report not in files
            or not all(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) for value in files.values())):
        raise ValueError("Old verification receipt has no valid delivered-file hashes")
    previous = receipt.get("output_dir")
    if not isinstance(previous, str) or not previous or Path(previous).is_absolute():
        raise ValueError("Old verification receipt needs a project-relative report directory")
    workspace, output = Path(outline["workspace"]), Path(outline["output_dir"])
    previous_output = (workspace / previous).resolve()
    no_links(previous_output, workspace)
    previous_base, previous_time = catalog.split_name(previous_output.name)
    if (previous_output.parent != output.parent or previous_base != catalog.split_name(output.name)[0]
            or previous_time is None
            or not datetime.fromisoformat(outline["created_at"]) <= datetime.fromisoformat(previous_time) <= datetime.fromisoformat(outline["updated_at"])):
        raise ValueError("Old verification receipt does not belong to an earlier version of this report")
    inputs = project_strings(inputs, relative(output, workspace), relative(previous_output, workspace))
    inputs["outline"]["updated_at"] = previous_time
    if receipt.get("research_digest") != digest(inputs):
        raise ValueError("Old research changed beyond report renaming; review it before superseded cleanup")
    return receipt, context


def cleanup_plan(work_dir, superseded_by=None):
    path, owner, outline = open_task(work_dir)
    successor = None
    if superseded_by is None:
        receipt, context = verified_delivery(path, outline)
    else:
        current_path, _, current_outline = open_task(superseded_by)
        if path == current_path:
            raise ValueError("A task cannot supersede itself")
        if cleanup_identity(outline) != cleanup_identity(current_outline):
            raise ValueError("Superseding task must belong to the same report identity and output directory")
        if run_time(current_outline["run_id"]) <= run_time(outline["run_id"]):
            raise ValueError("Superseding task must be strictly newer than the old task")
        current_plan = cleanup_plan(current_path)
        summary = catalog.report_summary(Path(outline["output_dir"]) / delivery_config(outline)["report"])
        if summary.get("run_id") != current_outline["run_id"] or summary.get("report_id") != outline["report_id"]:
            raise ValueError("Superseding task must be the verified author of the current report")
        receipt, context = historical_receipt(path, outline)
        successor = {"work_dir": str(current_path), "run_id": current_outline["run_id"],
                     "report_id": current_outline["report_id"], "plan_id": current_plan["plan_id"],
                     "completion": current_plan["completion"]}
    inventory = []
    for entry in sorted(path.rglob("*")):
        if entry.is_file():
            info = entry.stat()
            inventory.append({"path": entry.relative_to(path).as_posix(), "size": info.st_size, "mtime_ns": info.st_mtime_ns})
    seal = {"run_id": outline["run_id"], "owner_token": owner["token"], "receipt": receipt, "inventory": inventory}
    if successor is not None:
        seal["superseded_by"] = successor
    encoded = json.dumps(seal, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return {"eligible": True, "requires_confirmation": True, "plan_id": hashlib.sha256(encoded).hexdigest(),
            "work_dir": str(path), "preserve_output_dir": outline["output_dir"], "completion": context["completion"],
            "files_to_remove": len(inventory), "bytes_to_remove": sum(entry["size"] for entry in inventory),
            "cleanup_basis": "superseded" if successor is not None else "current",
            **({"superseded_by": successor} if successor is not None else {}),
            "note": "Plan only; eligible is not permission to delete. Obtain user confirmation for this exact task directory, then recheck plan_id and promptly use the native filesystem workflow. No files were deleted."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create")
    create.add_argument("--workspace", required=True, type=Path)
    create.add_argument("--topic", required=True)
    create.add_argument("--type", choices=sorted(validate_results.TYPES), dest="kind")
    create.add_argument("--perspective", choices=front.VIEWS, action="append", dest="perspectives")
    create.add_argument("--category", action="append", dest="categories", help="Override planned categories (repeatable)")
    create.add_argument("--plan-task", help="Select a plan task by ID, e.g. T001, for category inheritance")
    create.add_argument("--related-theme", action="append", dest="related_themes")
    create.add_argument("--depth", choices=("brief", "standard", "detailed"), default="standard")
    create.add_argument("--workflow", choices=("auto", "light", "full"), default="auto")
    create.add_argument("--item", action="append", dest="items")
    create.add_argument("--field", action="append", dest="fields")
    create.add_argument("--goal")
    create.add_argument("--github", help="User's confirmed GitHub login, without @")
    create.add_argument("--email", help="User's email; defaults to the current Git user.email")
    create.add_argument("--researcher", help="Legacy signature argument; use --github and --email for report attribution")
    create.add_argument("--theme", help="Classification theme such as agent-memory; defaults to general")
    create.add_argument("--target", help="Report subject/scope, independent of item ID: join any number of slug segments with __ (64 characters total); legacy - and -- names remain supported; single-object research defaults to the explicit item ID; comparisons add compare- when needed")
    create.add_argument("--native-target-name", help="Official Chinese product/project name, retained as an explicit directory naming exception")
    create.add_argument("--reference", action="append", dest="references", help="User-specified article URL; acquisition and body review are mandatory")
    create.add_argument("--output", type=Path, help="Report directory ending in __YYYYMMDD-HHmmss; existing and legacy timestamp names are retained")
    create.add_argument("--report", default="report.md")
    create.add_argument("--extra", action="append", default=[], help="Exact path=reason for a user-requested extra file")
    listing = commands.add_parser("list")
    listing.add_argument("--workspace", required=True, type=Path)
    listing.add_argument("--topic")
    for name in ("stamp-report", "show", "promote", "derive", "report-note", "sync-report-note", "verify", "cleanup-plan", "begin-update", "apply-update", "add-article", "fetch-articles", "download-article-images", "import-article", "review-article", "archive-article"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--work-dir", required=True, type=Path)
        if name == "promote":
            cmd.add_argument("--field", action="append", dest="fields")
        if name == "derive":
            cmd.add_argument("--github", help="GitHub login of this update's author")
            cmd.add_argument("--email", help="Email of this update's author")
        if name == "cleanup-plan":
            cmd.add_argument("--superseded-by", type=Path, help="Verified newer task for the same report; checks historical evidence and current delivery without rewriting either")
        if name == "begin-update":
            cmd.add_argument("--section", action="append", dest="sections")
            cmd.add_argument("--add-section", action="append", dest="added")
            cmd.add_argument("--allow-file", action="append", dest="allow_files")
            cmd.add_argument("--baseline-date")
            cmd.add_argument("--baseline-version")
        if name == "apply-update":
            cmd.add_argument("--sections-file", required=True, type=Path)
        if name == "add-article":
            cmd.add_argument("--url", action="append", required=True)
            cmd.add_argument("--optional", action="store_true")
        if name == "fetch-articles":
            cmd.add_argument("--id", action="append", dest="article_ids")
            cmd.add_argument("--images", choices=("remote", "all", "selected"), default="remote")
            cmd.add_argument("--image-url", action="append", default=[])
            cmd.add_argument("--proxy", choices=("env", "direct"), default="env")
            cmd.add_argument("--browser", action="store_true")
            cmd.add_argument("--refresh", action="store_true")
        if name == "download-article-images":
            cmd.add_argument("--id", required=True)
            selection = cmd.add_mutually_exclusive_group(required=True)
            selection.add_argument("--image-url", action="append", default=[])
            selection.add_argument("--all", action="store_true", dest="all_images")
            cmd.add_argument("--proxy", choices=("env", "direct"), default="env")
            cmd.add_argument("--refresh", action="store_true", help="Refresh selected images only; does not fetch or change the article body")
        if name == "import-article":
            cmd.add_argument("--url", required=True)
            cmd.add_argument("--file", required=True, type=Path)
            cmd.add_argument("--title", required=True)
            cmd.add_argument("--method", choices=("http", "browser", "pdf", "provided"), default="provided")
            cmd.add_argument("--final-url")
        if name in {"review-article", "archive-article"}:
            cmd.add_argument("--id", required=True)
        if name == "review-article":
            cmd.add_argument("--decision", choices=("accept", "reject"), required=True)
            cmd.add_argument("--reason", required=True)
        if name == "archive-article":
            cmd.add_argument("--citation", action="append", required=True)
            cmd.add_argument("--image", action="append", default=[])
            cmd.add_argument("--exception")
            cmd.add_argument("--replace", action="store_true")
    for name in ("themes", "init-themes", "add-theme"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--workspace", required=True, type=Path)
        if name == "add-theme":
            cmd.add_argument("--id", required=True)
            cmd.add_argument("--slug", required=True)
            cmd.add_argument("--name", required=True)
            cmd.add_argument("--parent")
            cmd.add_argument("--alias", action="append", default=[])
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.command == "themes":
            result = {"themes": list(catalog.read_registry(args.workspace).values())}
        elif args.command == "init-themes":
            result = catalog.initialize_registry(args.workspace)
        elif args.command == "add-theme":
            result = catalog.register_theme(args.workspace, args.id, args.slug, args.name, args.parent, args.alias)
        elif args.command == "stamp-report":
            from research_revision import stamp_report
            result = stamp_report(args.work_dir)
            args.work_dir = Path(result["work_dir"])
        elif args.command == "create":
            extras = []
            for value in args.extra:
                path, sep, reason = value.partition("=")
                if not sep:
                    raise ValueError("--extra uses path=reason")
                extras.append({"path": path, "reason": reason})
            kind = args.kind or (args.perspectives or [None])[0]
            if not kind:
                parser.error("create requires --perspective or --type")
            result = create_task(args.workspace, args.topic, kind, args.depth, args.workflow, args.items, args.fields, args.output, args.goal, extras, args.report, args.theme, args.references, args.target, args.native_target_name, github=args.github, email=args.email, researcher=args.researcher, perspectives=args.perspectives, categories=args.categories, related_themes=args.related_themes, plan_task=args.plan_task)
        elif args.command == "list":
            result = list_tasks(args.workspace, args.topic)
        elif args.command == "show":
            result = describe_task(args.work_dir)
        elif args.command == "promote":
            result = promote_task(args.work_dir, args.fields)
        elif args.command == "derive":
            result = derive_task(args.work_dir, github=args.github, email=args.email)
        elif args.command == "begin-update":
            result = begin_update(args.work_dir, args.sections, args.added, args.allow_files, args.baseline_date, args.baseline_version)
        elif args.command == "apply-update":
            result = apply_update(args.work_dir, validate_results.load_document(args.sections_file))
        elif args.command == "add-article":
            result = add_articles(args.work_dir, args.url, not args.optional)
        elif args.command in {"fetch-articles", "download-article-images", "import-article", "review-article", "archive-article"}:
            path, _, outline = open_task(args.work_dir)
            if args.command == "fetch-articles":
                result = articles.acquire(outline, args.images, args.image_url, args.proxy, args.browser, args.refresh, args.article_ids)
            elif args.command == "download-article-images":
                result = articles.download_images(outline, args.id, args.image_url, args.proxy, args.refresh, args.all_images)
            elif args.command == "import-article":
                result = articles.import_body(outline, args.url, args.file, args.title, args.method, args.final_url)
            elif args.command == "review-article":
                result = articles.review(outline, args.id, args.decision, args.reason)
            else:
                result = articles.archive(outline, args.id, args.citation, args.image, args.exception, args.replace)
            result["manifest"] = str(path / "articles.json")
        elif args.command == "report-note":
            path, _, outline = open_task(args.work_dir)
            context = report_context(path / "outline.json")
            if "researcher" in context:
                researcher_name(context["researcher"])
            report = Path(outline["output_dir"]) / context["delivery"]["report"]
            body = report.read_text(encoding="utf-8-sig") if report.exists() else "# " + outline["topic"]
            preview = front.render(context, body)
            print(front.FRONT.match(preview)[0].rstrip())
            return 0
        elif args.command == "sync-report-note":
            result = sync_report_note(args.work_dir)
        elif args.command == "verify":
            result = verify_task(args.work_dir)
        else:
            result = cleanup_plan(args.work_dir, args.superseded_by)
        workspace = args.workspace.resolve() if args.command in {"create", "list", "themes", "init-themes", "add-theme"} else Path(open_task(args.work_dir)[2]["workspace"])
        print(json.dumps(display_paths(result, workspace), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
