"""Tree report behavior, from multi-perspective creation through revision."""
import unittest
from pathlib import Path

import test_task_workflow as fixtures
from test_task_workflow import task, reports
import report_frontmatter as front
from research_revision import stamp_report


class ReportFrontMatter(unittest.TestCase):
    def setUp(self):
        fixtures.TaskWorkflow.setUp(self)
        task.catalog.register_theme(self.workspace, "harness-example", "example", "示例子主题", "harness")

    create = fixtures.TaskWorkflow.create
    populate = fixtures.TaskWorkflow.populate
    write_report = fixtures.TaskWorkflow.write_report

    def test_multi_view_round_trip(self):
        self.plan()
        views = ["paper", "open-source", "benchmark"]
        job = self.create(theme="harness-example", items=["iptc=I-PTC"], perspectives=views,
                          categories=["方法优化", "Benchmark"], related_themes=["harness"],
                          github="original-author", email="author@example.org")
        work, _, report = self.write_report(job)
        self.assertEqual(report.parent.parent.relative_to(self.workspace).as_posix(), "research-reports/harness/example")
        self.assertFalse(task.catalog.report_metadata_path(report).exists())
        data, body = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(data["perspectives"], views)
        self.assertEqual(data["categories"], ["方法优化", "Benchmark"])
        self.assertEqual(data["related_themes"], ["harness"])
        self.assertEqual(data["items"], [{"id": "iptc", "name": "I-PTC"}])
        internal = task.report_context(work / "outline.json")["items"][0]
        self.assertEqual(internal["type"], "paper")
        self.assertEqual(internal["version"], "v1")
        self.assertEqual(internal["completion"], "complete")
        self.assertEqual(data["created_by"], {"github": "original-author", "email": "author@example.org"})
        self.assertEqual(data["created_by"], data["updated_by"])
        for key in ("schema_version", "revision", "researcher"):
            self.assertNotIn(key, data)
        self.assertNotIn("> 调研状态", body)
        self.assertFalse(task.sync_report_note(work)["updated"])
        self.assertTrue(task.verify_task(work)["verified"])
        child = Path(task.derive_task(work, github="next-editor", email="editor@example.org")["work_dir"])
        task.begin_update(child, ["## 分析"])
        self.assertEqual(task.open_task(child)[2]["update"]["baseline_version"], "I-PTC（v1）")
        self.assertEqual(task.open_task(child)[2]["update"]["baseline_date"], "2026-11-08")
        task.apply_update(child, {"## 分析": "## 分析\n\n核对[原文](https://example.org/original)。"})
        changed = stamp_report(child, "2026-11-09T13:14:15+08:00")
        result = Path(changed["output_dir"]) / "report.md"
        current, _ = front.split(result.read_text(encoding="utf8"))
        self.assertEqual(current["updated_by"], {"github": "next-editor", "email": "editor@example.org"})
        for key in ("schema_version", "revision", "researcher"):
            self.assertNotIn(key, current)
        for key in ("report_id", "created_at", "created_by", "categories", "related_themes", "perspectives"):
            self.assertEqual(current[key], data[key])
        self.assertTrue(task.verify_task(changed["work_dir"])["verified"])
        resume = task.create_task(self.workspace, "复核", "benchmark", output=result.parent,
                                  items=["iptc=I-PTC"], perspectives=views[::-1])
        self.assertEqual(resume["report_id"], data["report_id"])

    def plan(self, extra=""):
        path = self.workspace / "research-reports/harness/example/plan.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("""---
schema_version: 3
kind: research-plan
theme: harness-example
---
## 工作分类

| 工作分类 | 判断依据 |
| --- | --- |
| 方法优化 | 改进实现 |
| Benchmark | 提供评测 |

## 对象与任务

| ID | 对象 ID | 工作分类 |
| --- | --- | --- |
| T001 | `iptc` | 方法优化、Benchmark |
""" + extra, encoding="utf8")
        return path

    def test_legacy_metadata_is_rewritten_without_losing_report_identity(self):
        import yaml
        work, _, report = self.write_report(self.create(github="first-author", email="first@example.org"))
        saved, body = front.split(report.read_text(encoding="utf8"))
        legacy = {key: value for key, value in saved.items() if key not in {"created_by", "updated_by"}}
        legacy.update(schema_version=3, revision=7, researcher="first-author")
        legacy["items"] = task.report_context(work / "outline.json")["items"]
        report.write_text("---\n" + yaml.safe_dump(legacy, allow_unicode=True) + "---\n" + body, encoding="utf8")
        self.assertTrue(reports.validate(report.parent)["valid"])
        self.assertTrue(task.sync_report_note(work)["updated"])
        current, current_body = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(current_body, body)
        for key in ("report_id", "created_at", "updated_at", "created_by", "updated_by"):
            self.assertEqual(current[key], saved[key])
        self.assertEqual(current["items"], saved["items"])
        for key in ("schema_version", "revision", "researcher"):
            self.assertNotIn(key, current)
        self.assertTrue(task.verify_task(work)["verified"])

    def test_old_task_retains_attribution_from_a_migrated_report(self):
        work, outline, report = self.write_report(self.create(github="first-author", email="first@example.org"))
        saved, _ = front.split(report.read_text(encoding="utf8"))
        outline.pop("created_by")
        outline.pop("updated_by")
        outline.update(researcher="first-author", report_revision=9)
        task.write_json(work / "outline.json", outline)
        task.sync_report_note(work)
        current, _ = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(current["created_by"], saved["created_by"])
        self.assertEqual(current["updated_by"], saved["updated_by"])
        self.assertTrue(task.verify_task(work)["verified"])

    def test_report_creator_survives_a_new_run_before_the_first_delivery(self):
        first = self.create(github="first-author", email="first@example.org")
        next_job = self.create(github="next-editor", email="editor@example.org")
        self.assertEqual(first["report_id"], next_job["report_id"])
        _, _, report = self.write_report(next_job)
        meta, _ = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(meta["created_by"], first["created_by"])
        self.assertEqual(meta["updated_by"], {"github": "next-editor", "email": "editor@example.org"})

    def test_attribution_validation_and_creator_preservation(self):
        work, _, report = self.write_report(self.create(github="first-author", email="first@example.org"))
        saved, body = front.split(report.read_text(encoding="utf8"))
        for value in ({"github": "author"}, {"github": "@author", "email": "a@example.org"},
                      {"github": "author", "email": "invalid"}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                front.validate({**saved, "updated_by": value}, body)
        context = task.report_context(work / "outline.json")
        context["created_by"] = {"github": "other-author", "email": "other@example.org"}
        with self.assertRaisesRegex(ValueError, "creator changed"):
            front.render(context, report.read_text(encoding="utf8"))

    def test_plan_drives_categories_but_report_keeps_its_actual_selection(self):
        plan = self.plan()
        args = dict(theme="harness-example", items=["iptc=I-PTC"])
        job = self.create(**args)
        self.assertEqual(job["categories"], ["方法优化", "Benchmark"])
        _, _, report = self.write_report(job)
        self.assertEqual(front.split(report.read_text(encoding="utf8"))[0]["categories"], job["categories"])
        self.plan("| T002 | iptc | Benchmark |\n")
        self.assertEqual(self.create(output=report.parent)["categories"], job["categories"])
        with self.assertRaisesRegex(ValueError, "plan-task"):
            self.create(**args, target="other")
        self.assertEqual(self.create(**args, target="two", plan_task="T002")["categories"], ["Benchmark"])
        self.assertEqual(self.create(**args, target="three", categories=["方法优化"])["categories"], ["方法优化"])
        with self.assertRaisesRegex(ValueError, "不匹配"):
            self.create(theme="harness-example", items=["other=Other"], plan_task="T001")
        plan.write_text(plan.read_text(encoding="utf8").replace("Benchmark", "评测"), encoding="utf8")
        self.assertFalse(reports.validate(report.parent)["valid"])

    def test_invalid_plan_and_undeclared_categories(self):
        args = dict(theme="harness-example", items=["iptc=I-PTC"])
        with self.assertRaisesRegex(ValueError, "未在本主题"):
            self.create(**args, categories=["其他"])
        for bad in ("方法优化、方法优化", "未知分类", "方法优化、"):
            self.plan(f"| T002 | demo | {bad} |\n")
            with self.assertRaises(ValueError):
                self.create(**args)
        self.plan()
        with self.assertRaisesRegex(ValueError, "未在本主题"):
            self.create(theme="harness-architecture", categories=["Benchmark"])

    def test_ambiguous_or_unrecognized_yaml_is_not_overwritten(self):
        work, _, report = self.write_report(self.create())
        original = report.read_text(encoding="utf8")
        for value in ("schema_version: 4", "schema_version: 3\ncustom: agent",
                      "schema_version: 3\nstatus: partial"):
            report.write_text(original.replace("kind: research", value + "\nkind: research"), encoding="utf8")
            before = report.read_bytes()
            self.assertFalse(reports.validate(report.parent, work / "outline.json")["valid"])
            with self.assertRaises(ValueError):
                task.sync_report_note(work)
            self.assertEqual(report.read_bytes(), before)

    def test_scope_and_labels(self):
        fields = {"api": {"applies_to": ["open-source"]}, "score": {"applies_to": ["benchmark"]}}
        self.assertEqual(task.validate_results.applicable_fields(
            fields, "x", "paper", {"x": {}}, ["paper", "benchmark"]), {"score"})
        for args in (dict(perspectives=["paper", "paper"]), dict(related_themes=["general"]),
                     dict(related_themes=["not-a-theme"]), dict(categories=[""])):
            with self.assertRaises(ValueError):
                self.create(**args)


    def test_registered_child_named_benchmark_is_not_a_legacy_type(self):
        job = task.create_task(self.workspace, "评测", "benchmark", items=["demo=Demo"],
                               output="research-reports/super-agent/benchmark/demo__20261108-120000")
        self.assertEqual(job["theme_id"], "super-agent-benchmark")
        self.assertEqual(task.open_task(job["work_dir"])[2]["report_format"], 3)

    def test_restoring_report_without_item_uses_stable_identity(self):
        _, _, report = self.write_report(self.create(theme="harness-example", items=["codex=Codex"],
                                                      target="ptc-implementation"))
        self.assertEqual(report.parent.name, "codex__ptc-implementation__20261108-120000")
        restored = self.create(output=report.parent)
        self.assertEqual(task.open_task(restored["work_dir"])[2]["items"][0]["id"], "codex")
        with self.assertRaisesRegex(ValueError, "different objects"):
            self.create(output=report.parent, items=["other=Other"])

    def test_compact_comparison_items_support_implicit_resume(self):
        items = ["one=One", "two=Two"]
        work, _, report = self.write_report(self.create(items=items))
        meta, _ = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(meta["items"], [{"id": "one", "name": "One"}, {"id": "two", "name": "Two"}])
        resumed = self.create(items=items)
        self.assertEqual(resumed["report_id"], meta["report_id"])
        with self.assertRaisesRegex(ValueError, "different objects"):
            self.create(items=["one=One", "three=Three"])
        self.assertTrue(task.verify_task(work)["verified"])

    def test_current_items_reject_execution_details(self):
        _, _, report = self.write_report(self.create())
        meta, body = front.split(report.read_text(encoding="utf8"))
        for key, value in (("type", "paper"), ("version", "v1"), ("completion", "complete")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "only id and name"):
                front.validate({**meta, "items": [{**meta["items"][0], key: value}]}, body)

    def test_leaf_status_comes_from_registry_not_disk(self):
        registry = task.catalog.read_registry(self.workspace)
        self.assertFalse(registry["harness"]["is_leaf"])
        self.assertTrue(registry["harness-example"]["is_leaf"])
        for kind in front.VIEWS:
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "叶子主题.*harness-example"):
                task.create_task(self.workspace, "专题", kind, theme="harness", target="demo")
        with self.assertRaisesRegex(ValueError, "叶子主题"):
            self.create(output="research-reports/harness/paper/demo__20261108-120000")
        self.assertFalse((self.workspace / "research-reports").exists())
        job = task.create_task(self.workspace, "综合分析", "analysis", theme="harness", target="routes")
        self.assertEqual(Path(job["output_dir"]).parent, self.workspace / "analysis-reports/harness")

    def test_new_registered_child_requires_reclassification_of_parent_work(self):
        work, _, report = self.write_report(self.create(theme="harness-example"))
        original = report.read_bytes()
        task.catalog.register_theme(self.workspace, "example-cost", "cost", "成本", "harness-example")
        self.assertFalse(task.catalog.theme_entry(self.workspace, "harness-example")["is_leaf"])
        self.assertFalse(reports.validate(report.parent)["valid"])
        self.assertFalse(reports.validate(report.parent, work / "outline.json")["valid"])
        self.assertEqual(report.read_bytes(), original)
        self.assertNotIn("is_leaf", (self.workspace / "themes.yaml").read_text(encoding="utf8"))
