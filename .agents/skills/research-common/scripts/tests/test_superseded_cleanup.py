"""Obsolete runs can be retired only against an unchanged, verified successor."""

from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_task_workflow as fixtures
from test_task_workflow import task
from research_revision import stamp_report


class SupersededCleanup(unittest.TestCase):
    setUp = fixtures.TaskWorkflow.setUp
    create = fixtures.TaskWorkflow.create
    populate = fixtures.TaskWorkflow.populate
    write_report = fixtures.TaskWorkflow.write_report

    def job_at(self, minute, **kwargs):
        with patch.object(task, "datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime.fromisoformat(f"2026-11-08T04:{minute:02}:00+00:00")
            return self.create(**kwargs)

    def pair(self, *, workflow="full", rename=True, partial=False, same_second=False):
        kwargs = {"depth": "brief" if workflow == "light" else "standard",
                  "extras": [{"path": "exports/schema.txt", "reason": "Requested editable source"}]}
        old_job = self.job_at(0, **kwargs)
        # The requested attachment is present before verification and stays delivered.
        extra = Path(old_job["output_dir"]) / "exports/schema.txt"
        extra.parent.mkdir()
        extra.write_text("persistent attachment", encoding="utf-8")
        old, _, report = self.write_report(old_job, partial=partial)
        task.verify_task(old)
        current_job = self.job_at(0 if same_second else 10, output=report.parent, **kwargs)
        current, _, report = self.write_report(current_job, partial=partial)
        old_run = old.name
        if rename:
            stamped = stamp_report(current, at="2026-11-08T12:30:00+08:00")
            current = Path(stamped["work_dir"])
            report = Path(stamped["output_dir"]) / "report.md"
            old = report.parent / ".tmp" / old_run
        task.verify_task(current)
        return old, current, report

    def snapshot(self, root):
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def test_renamed_light_and_full_runs_have_read_only_stable_previews(self):
        for workflow in ("light", "full"):
            with self.subTest(workflow=workflow):
                # Use a distinct report for each workflow within this workspace.
                with patch.object(self, "create", side_effect=lambda **kw: fixtures.TaskWorkflow.create(self, target=workflow, **kw)):
                    old, current, report = self.pair(workflow=workflow)
                before = self.snapshot(report.parent)
                with self.assertRaises(ValueError):
                    task.cleanup_plan(old)
                plan = task.cleanup_plan(old, superseded_by=current)
                self.assertTrue(plan["eligible"])
                self.assertTrue(plan["requires_confirmation"])
                self.assertEqual(plan["cleanup_basis"], "superseded")
                self.assertEqual(plan["work_dir"], str(old))
                self.assertEqual(plan["superseded_by"]["work_dir"], str(current))
                self.assertEqual(plan["preserve_output_dir"], str(report.parent))
                self.assertEqual(plan["plan_id"], task.cleanup_plan(old, current)["plan_id"])
                self.assertEqual(plan["files_to_remove"], len(self.snapshot(old)))
                self.assertEqual(plan["bytes_to_remove"], sum(map(len, self.snapshot(old).values())))
                self.assertEqual(before, self.snapshot(report.parent))

    def test_verified_partial_successor_is_allowed_and_disclosed(self):
        old, current, _ = self.pair(partial=True)
        plan = task.cleanup_plan(old, current)
        self.assertEqual(plan["completion"], "partial")
        self.assertEqual(plan["superseded_by"]["completion"], "partial")

    def test_supersession_without_a_directory_rename(self):
        old, current, _ = self.pair(rename=False)
        self.assertTrue(task.cleanup_plan(old, current)["eligible"])

    def test_changed_old_evidence_is_rejected_in_both_workflows(self):
        for workflow in ("light", "full"):
            with self.subTest(workflow=workflow):
                with patch.object(self, "create", side_effect=lambda **kw: fixtures.TaskWorkflow.create(self, target=workflow, **kw)):
                    old, current, _ = self.pair(workflow=workflow)
                if workflow == "light":
                    with (old / "notes.md").open("a", encoding="utf-8") as stream:
                        stream.write("\nNew, unpublished evidence.\n")
                else:
                    result = next((old / "results").glob("*.json"))
                    data = json.loads(result.read_text(encoding="utf-8"))
                    data["fields"]["overview"]["value"] = "Unpublished revised conclusion"
                    task.write_json(result, data)
                with self.assertRaisesRegex(ValueError, "changed beyond report renaming"):
                    task.cleanup_plan(old, current)

    def test_changed_old_scope_is_rejected(self):
        old, current, _ = self.pair()
        _, _, outline = task.open_task(old)
        outline["goal"] += " and a new question"
        task.write_json(old / "outline.json", outline)
        with self.assertRaises(ValueError):
            task.cleanup_plan(old, current)

    def test_missing_and_mismatched_old_receipts_are_rejected(self):
        old, current, _ = self.pair()
        receipt_path = old / "verified.json"
        original = receipt_path.read_bytes()
        for key, value in (("run_id", current.name), ("completion", "blocked"),
                           ("output_dir", "../outside/report__20261108-120000"),
                           ("research_digest", "0" * 64), ("files", {})):
            data = json.loads(original)
            data[key] = value
            task.write_json(receipt_path, data)
            with self.subTest(key=key), self.assertRaises(ValueError):
                task.cleanup_plan(old, current)
        receipt_path.unlink()
        with self.assertRaises(OSError):
            task.cleanup_plan(old, current)

    def test_current_report_attachment_and_evidence_changes_are_rejected(self):
        old, current, report = self.pair()
        targets = [report, report.parent / "exports/schema.txt", current / "results/item-1.json",
                   current / "verified.json", report.with_suffix(".meta.json")]
        for target in targets:
            original = target.read_bytes()
            target.write_bytes(original + b"\nchanged\n")
            with self.subTest(target=target.name), self.assertRaises(ValueError):
                task.cleanup_plan(old, current)
            target.write_bytes(original)
        self.assertTrue(task.cleanup_plan(old, current)["eligible"])

    def test_unverified_successor_and_missing_current_report_are_rejected(self):
        old, current, report = self.pair()
        receipt = current / "verified.json"
        original = receipt.read_bytes()
        receipt.unlink()
        with self.assertRaises(OSError):
            task.cleanup_plan(old, current)
        receipt.write_bytes(original)
        report.unlink()
        with self.assertRaises(ValueError):
            task.cleanup_plan(old, current)

    def test_other_reports_and_conflicting_stable_identity_are_rejected(self):
        old, current, _ = self.pair()
        other, _, _ = self.write_report(self.job_at(20, target="unrelated"))
        task.verify_task(other)
        with self.assertRaisesRegex(ValueError, "same report identity"):
            task.cleanup_plan(old, other)
        _, _, outline = task.open_task(old)
        for key, value in (("report_id", "report-" + "a" * 32),
                           ("created_at", "2026-11-08T11:00:00+08:00")):
            changed = {**outline, key: value}
            task.write_json(old / "outline.json", changed)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "same report identity"):
                task.cleanup_plan(old, current)
        task.write_json(old / "outline.json", outline)

    def test_self_older_and_same_second_successors_are_rejected(self):
        old, current, _ = self.pair()
        with self.assertRaisesRegex(ValueError, "itself"):
            task.cleanup_plan(old, old)
        with self.assertRaisesRegex(ValueError, "strictly newer"):
            task.cleanup_plan(current, old)
        with patch.object(self, "create", side_effect=lambda **kw: fixtures.TaskWorkflow.create(self, target="same-second", **kw)):
            old, current, _ = self.pair(same_second=True)
        with self.assertRaisesRegex(ValueError, "strictly newer"):
            task.cleanup_plan(old, current)

    def test_plan_binds_both_task_inventories_and_keeps_successor_until_last(self):
        old, current, _ = self.pair()
        first = task.cleanup_plan(old, current)
        scratch = current / "scratch"
        scratch.mkdir(exist_ok=True)
        (scratch / "new.txt").write_text("new current scratch", encoding="utf-8")
        second = task.cleanup_plan(old, current)
        self.assertNotEqual(first["plan_id"], second["plan_id"])
        self.assertEqual(first["files_to_remove"], second["files_to_remove"])
        (old / "new.txt").write_text("old scratch", encoding="utf-8")
        third = task.cleanup_plan(old, current)
        self.assertNotEqual(second["plan_id"], third["plan_id"])
        self.assertEqual(third["files_to_remove"], second["files_to_remove"] + 1)
        current.rename(current.with_name("missing-successor"))
        with self.assertRaises(ValueError):
            task.cleanup_plan(old, current)

    def test_cli_and_legacy_launcher_keep_supersession_paths_portable(self):
        old, current, report = self.pair()
        scripts = [Path(task.__file__).resolve(), fixtures.SCRIPTS.parents[1] / "research/scripts/research_task.py"]
        for script in scripts:
            command = [sys.executable, "-X", "utf8", "-B", str(script), "cleanup-plan",
                       "--work-dir", old.relative_to(self.workspace).as_posix(),
                       "--superseded-by", current.relative_to(self.workspace).as_posix()]
            run = subprocess.run(command, cwd=self.workspace, text=True, encoding="utf-8", capture_output=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            plan = json.loads(run.stdout)
            self.assertEqual(plan["work_dir"], old.relative_to(self.workspace).as_posix())
            self.assertEqual(plan["superseded_by"]["work_dir"], current.relative_to(self.workspace).as_posix())
            self.assertEqual(plan["preserve_output_dir"], report.parent.relative_to(self.workspace).as_posix())

    def test_superseded_proof_survives_project_relocation(self):
        old, current, _ = self.pair()
        copied = self.root / "relocated"
        shutil.copytree(self.workspace, copied)
        plan = task.cleanup_plan(copied / old.relative_to(self.workspace), copied / current.relative_to(self.workspace))
        self.assertTrue(plan["eligible"])

    def test_linked_temporary_entries_remain_rejected(self):
        old, current, report = self.pair()
        linked = old / "linked.md"
        try:
            linked.symlink_to(report)
        except OSError as error:
            self.skipTest(f"Symlink privilege unavailable: {error}")
        with self.assertRaisesRegex(ValueError, "linked"):
            task.cleanup_plan(old, current)


if __name__ == "__main__":
    unittest.main()
