"""Exercise public metadata writers independently of legacy task layout flags."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_task_workflow as fixtures
from test_task_workflow import task, context
import report_frontmatter as front
from research_revision import stamp_report


class MetadataRoutes(unittest.TestCase):
    def setUp(self):
        fixtures.TaskWorkflow.setUp(self)
        task.catalog.register_theme(self.workspace, 'metadata-demo', 'metadata-demo', 'Metadata', 'harness')

    create = fixtures.TaskWorkflow.create
    populate = fixtures.TaskWorkflow.populate
    write_report = fixtures.TaskWorkflow.write_report

    def assert_current(self, report):
        meta, body = front.split(report.read_text(encoding='utf-8-sig'))
        front.validate(meta, body)
        self.assertTrue({'kind', 'report_id', 'title', 'theme', 'target', 'related_themes', 'perspectives',
                         'categories', 'items', 'status', 'created_at', 'updated_at', 'created_by', 'updated_by'} <= meta.keys())
        self.assertFalse({'schema_version', 'revision', 'researcher'} & meta.keys())
        self.assertTrue(all(set(item) == {'id', 'name'} for item in meta['items']))
        self.assertEqual(set(meta['created_by']), {'github', 'email'})
        self.assertEqual(set(meta['updated_by']), {'github', 'email'})
        self.assertFalse(task.catalog.report_metadata_path(report).exists())
        return meta, body

    def remove_layout_flag(self, work, remove_labels=False):
        _, _, outline = task.open_task(work)
        for key in ('report_format', 'report_revision') + (('perspectives', 'categories', 'related_themes') if remove_labels else ()):
            outline.pop(key, None)
        task.write_json(Path(work) / 'outline.json', outline)
        return outline

    def test_new_reports_for_every_perspective_in_full_and_light_workflows(self):
        for kind in (*front.VIEWS, 'analysis'):
            for workflow in ('full', 'light'):
                with self.subTest(kind=kind, workflow=workflow):
                    key = kind + '-' + workflow
                    job = task.create_task(self.workspace, key, kind, depth='brief' if workflow == 'light' else 'standard',
                                           workflow=workflow, theme='metadata-demo', target=key, items=[key + '=' + key],
                                           github='technologyHu', email='huenrui@zju.edu.cn')
                    work, _, report = self.write_report(job)
                    meta, _ = self.assert_current(report)
                    self.assertEqual(meta['items'], [{'id': key, 'name': key}])
                    self.assertEqual(meta['perspectives'], [] if kind == 'analysis' else [kind])
                    self.assertEqual(meta['created_by'], {'github': 'technologyHu', 'email': 'huenrui@zju.edu.cn'})
                    self.assertEqual(meta['created_by'], meta['updated_by'])
                    self.assertTrue(task.verify_task(work)['verified'])

    def test_old_task_without_layout_flag_can_sync_update_and_stamp_current_report(self):
        for remove_labels in (False, True):
            with self.subTest(remove_labels=remove_labels):
                views = ['paper'] if remove_labels else ['paper', 'open-source']
                work, _, report = self.write_report(self.create(theme='metadata-demo', target='scope-' + str(remove_labels).lower(),
                                                                  perspectives=views, github='original-author', email='author@example.org'))
                before, _ = self.assert_current(report)
                outline = self.remove_layout_flag(work, remove_labels)
                outline['updated_by'] = {'github': 'next-editor', 'email': 'editor@example.org'}
                task.write_json(work / 'outline.json', outline)
                task.sync_report_note(work)
                task.begin_update(work, ['## 分析'])
                task.apply_update(work, {'## 分析': '## 分析\n\n复查[依据](https://example.org/original)。'})
                stamped = stamp_report(work, '2026-11-09T13:14:15+08:00')
                report = Path(stamped['output_dir']) / 'report.md'
                after, _ = self.assert_current(report)
                for key in ('report_id', 'created_at', 'created_by', 'perspectives'):
                    self.assertEqual(after[key], before[key])
                self.assertEqual(after['updated_by'], outline['updated_by'])
                self.assertEqual(report.parent.parent, self.workspace / 'research-reports/harness/metadata-demo')
                self.assertTrue(task.verify_task(stamped['work_dir'])['verified'])

    def legacy_sidecar(self):
        work, _ = self.populate(self.create(theme='metadata-demo', github='original-author', email='author@example.org'))
        outline = self.remove_layout_flag(work, True)
        summary = task.report_context(work / 'outline.json')
        report = Path(outline['output_dir']) / 'report.md'
        report.write_text('# 旧报告\n\n' + context.render_report_note(summary) +
                          '\n## 分析\n\n原有[依据](https://example.org/original)。\n', encoding='utf-8')
        metadata = task.catalog.report_metadata_path(report)
        metadata.write_bytes(context.report_metadata_bytes(summary))
        self.assertTrue(task.verify_task(work)['verified'])
        return work, report, metadata.read_bytes()

    def test_sidecar_resume_migrates_to_yaml_and_keeps_original_metadata(self):
        work, report, original_metadata = self.legacy_sidecar()
        task.sync_report_note(work)
        meta, body = self.assert_current(report)
        self.assertIn('原有[依据]', body)
        backups = list((work / 'scratch/legacy-metadata').glob('*.meta.json'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original_metadata)
        self.assertEqual(meta['created_by']['github'], 'original-author')
        self.assertFalse(task.sync_report_note(work)['updated'])
        self.assertTrue(task.verify_task(work)['verified'])

    def test_fresh_task_can_resume_a_nested_report_with_legacy_sidecar(self):
        _, report, original_metadata = self.legacy_sidecar()
        before = json.loads(original_metadata)
        job = self.create(output=report.parent, github='next-editor', email='editor@example.org')
        work, _, report = self.write_report(job)
        after, _ = self.assert_current(report)
        self.assertEqual(after['report_id'], before['report_id'])
        self.assertEqual(after['created_at'], before['created_at'])
        self.assertEqual(after['created_by'], before['created_by'])
        self.assertEqual(after['updated_by'], {'github': 'next-editor', 'email': 'editor@example.org'})
        backups = list((work / 'scratch/legacy-metadata').glob('*.meta.json'))
        self.assertEqual(backups[0].read_bytes(), original_metadata)
        self.assertTrue(task.verify_task(work)['verified'])

    def test_stamp_without_prior_sync_also_migrates_legacy_sidecar(self):
        work, _, original_metadata = self.legacy_sidecar()
        stamped = stamp_report(work, '2026-11-09T13:14:15+08:00')
        self.assert_current(Path(stamped['output_dir']) / 'report.md')
        backups = list((Path(stamped['work_dir']) / 'scratch/legacy-metadata').glob('*.meta.json'))
        self.assertEqual(backups[0].read_bytes(), original_metadata)
        self.assertTrue(task.verify_task(stamped['work_dir'])['verified'])

    def test_sidecar_migration_failure_preserves_both_original_files(self):
        work, report, metadata = self.legacy_sidecar()
        original = report.read_bytes()
        with patch('research_revision.move_directory', side_effect=OSError('simulated move failure')):
            with self.assertRaisesRegex(OSError, 'simulated'):
                task.sync_report_note(work)
        self.assertEqual(report.read_bytes(), original)
        self.assertEqual(task.catalog.report_metadata_path(report).read_bytes(), metadata)

    def test_legacy_creator_is_preserved_when_a_different_user_resumes(self):
        work, report, raw = self.legacy_sidecar()
        saved = json.loads(raw)
        saved.pop('created_by')
        saved.pop('updated_by')
        saved['researcher'] = 'original-author'
        task.catalog.report_metadata_path(report).write_text(json.dumps(saved), encoding='utf-8')
        _, _, outline = task.open_task(work)
        outline.pop('created_by')
        outline['updated_by'] = {'github': 'next-editor', 'email': 'editor@example.org'}
        task.write_json(work / 'outline.json', outline)
        task.sync_report_note(work)
        meta, _ = self.assert_current(report)
        self.assertEqual(meta['created_by'], {'github': 'original-author', 'email': None})
        self.assertEqual(meta['updated_by'], outline['updated_by'])
        self.assertTrue(task.verify_task(work)['verified'])

    def test_missing_identity_stops_without_creating_legacy_metadata(self):
        work, _, report = self.write_report(self.create())
        original = report.read_bytes()
        outline = task.open_task(work)[2]
        snapshot = task.report_context(work / 'outline.json')
        snapshot.pop('report_id')
        with self.assertRaisesRegex(ValueError, 'lacks report identity'):
            task.replace_report(work, outline, report, original.decode('utf-8'), task.research_update.sha(report), snapshot)
        self.assertEqual(report.read_bytes(), original)
        self.assertFalse(task.catalog.report_metadata_path(report).exists())

    def test_preview_uses_latest_metadata_for_both_cli_entrypoints_and_custom_report_name(self):
        work, _, report = self.write_report(self.create(theme='metadata-demo', report='details.md'))
        self.remove_layout_flag(work, True)
        common = Path(task.__file__).resolve()
        legacy = common.parents[2] / 'research/scripts/research_task.py'
        outputs = []
        for entry in (common, legacy):
            result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(entry), 'report-note', '--work-dir', str(work)],
                                    cwd=self.workspace, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            meta, _ = front.split(result.stdout)
            self.assertEqual(meta['title'], '示例调研报告')
            self.assertFalse({'schema_version', 'revision', 'researcher'} & meta.keys())
            self.assertTrue(all(set(item) == {'id', 'name'} for item in meta['items']))
            outputs.append(result.stdout)
        self.assertEqual(*outputs)


if __name__ == '__main__':
    unittest.main()
