"""v2 report behavior, from multi-perspective creation through revision."""
import unittest
from pathlib import Path

import test_task_workflow as fixtures
from test_task_workflow import task, reports
import report_frontmatter as front
from research_revision import stamp_report


class ReportFrontMatter(unittest.TestCase):
    setUp = fixtures.TaskWorkflow.setUp
    create = fixtures.TaskWorkflow.create
    populate = fixtures.TaskWorkflow.populate
    write_report = fixtures.TaskWorkflow.write_report

    def test_multi_view_round_trip(self):
        views = ["paper", "open-source", "benchmark"]
        job = self.create(theme="agent-memory", items=["iptc=I-PTC"], perspectives=views,
                          categories=["方法优化", "Benchmark"], related_themes=["harness"])
        work, _, report = self.write_report(job)
        self.assertEqual(report.parent.parent.relative_to(self.workspace).as_posix(), "research-reports/agent/memory")
        self.assertFalse(task.catalog.report_metadata_path(report).exists())
        data, body = front.split(report.read_text(encoding="utf8"))
        self.assertEqual(data["perspectives"], views)
        self.assertEqual(data["categories"], ["方法优化", "Benchmark"])
        self.assertEqual(data["related_themes"], ["harness"])
        self.assertNotIn("> 调研状态", body)
        self.assertFalse(task.sync_report_note(work)["updated"])
        self.assertTrue(task.verify_task(work)["verified"])
        child = Path(task.derive_task(work)["work_dir"])
        task.begin_update(child, ["## 分析"])
        task.apply_update(child, {"## 分析": "## 分析\n\n核对[原文](https://example.org/original)。"})
        changed = stamp_report(child, "2026-11-09T13:14:15+08:00")
        result = Path(changed["output_dir"]) / "report.md"
        current, _ = front.split(result.read_text(encoding="utf8"))
        self.assertEqual(current["revision"], 2)
        for key in ("report_id", "created_at", "categories", "related_themes", "perspectives"):
            self.assertEqual(current[key], data[key])
        self.assertTrue(task.verify_task(changed["work_dir"])["verified"])
        resume = task.create_task(self.workspace, "复核", "benchmark", output=result.parent,
                                  items=["iptc=I-PTC"], perspectives=views[::-1])
        self.assertEqual(resume["report_id"], data["report_id"])

    def test_ambiguous_or_unrecognized_yaml_is_not_overwritten(self):
        work, _, report = self.write_report(self.create())
        original = report.read_text(encoding="utf8")
        for value in ("schema_version: 4", "schema_version: 3\ncustom: agent",
                      "schema_version: 3\nstatus: partial"):
            report.write_text(original.replace("schema_version: 3", value), encoding="utf8")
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
        _, _, report = self.write_report(self.create(theme="harness-ptc", items=["codex=Codex"],
                                                      target="ptc-implementation"))
        self.assertEqual(report.parent.name, "codex__ptc-implementation__20261108-120000")
        restored = self.create(output=report.parent)
        self.assertEqual(task.open_task(restored["work_dir"])[2]["items"][0]["id"], "codex")
        with self.assertRaisesRegex(ValueError, "different objects"):
            self.create(output=report.parent, items=["other=Other"])
