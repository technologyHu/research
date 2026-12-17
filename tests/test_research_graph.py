import json
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from research_graph import build_graph, parse_markdown, next_steps, resolve_link, update_readme, generate_artifacts, work_ids, START, END
import research_graph_delivery as delivery
from research_graph_publication import publication_manifest, ASSETS
import hashlib


class ResearchGraphTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.addCleanup(self.temp.cleanup)

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target

    def report(self, path="agents/paper/one/report.md", completion="partial", run="run-1", items=None):
        summary = {"completion": completion, "run_id": run, "items": items or []}
        return self.write(path, "# 报告一\n\n<!-- research-summary\n" + json.dumps(summary) + "\n-->\n")

    def plan(self, extra="", status="active"):
        return self.write("agents/plan.md", f"""---
theme_id: agents
title: 智能体
status: {status}
revision: 2
updated_at: 2026-11-06
---
# 主题计划
## 对象与任务
| ID | 问题 | 类型／对象 | 本次目标 | 优先级 | 前置任务 | 状态 | 实际 run_id |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T001 | Q001 | paper／对象甲 | 分析方法 | P0 | 无 | done | run-1 |
| T002 | Q002 | paper／对象乙 | 对照分析 | P1 | T001 | blocked | run-2 |
## 成果索引
{extra}
""")

    def build(self):
        paths = {p.relative_to(self.root).as_posix() for p in self.root.rglob("*.md")}
        if (self.root / "themes.yaml").is_file():
            paths.add("themes.yaml")
        return build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)

    def registry(self):
        self.write("themes.yaml", json.dumps({"schema_version": 1, "themes": [
            {"id": "agent", "slug": "agent", "name": "Agent", "parent": None},
            {"id": "agent-memory", "slug": "memory", "name": "记忆", "parent": "agent", "aliases": ["memory"]},
            {"id": "agent-memory-architecture", "slug": "architecture", "name": "架构", "parent": "agent-memory"},
            {"id": "agent-memory-evaluation", "slug": "evaluation", "name": "评测", "parent": "agent-memory"}]}))

    def test_flat_report_has_one_identity_across_views_and_categories(self):
        self.registry()
        self.write("research-reports/agent__memory/plan.md",
                   "---\nkind: research-plan\ntheme: agent-memory\n---\n# 记忆调研计划\n")
        self.write("research-reports/agent__memory/demo__20261108-120000/report.md", """---
schema_version: 2
kind: research
report_id: report-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
title: 记忆研究
theme: agent-memory
target: demo
perspectives: [paper, open-source]
categories: [机制, 对比]
related_themes: [agent-memory-architecture]
items: [{id: demo, name: Demo}]
status: complete
revision: 1
created_at: '2026-11-08T12:00:00+08:00'
updated_at: '2026-11-08T12:00:00+08:00'
---
# 记忆研究
""")
        graph = self.build()
        self.assertEqual(graph["stats"], dict(themes=1, types=2, objects=1, reports=1))
        work, = [n for n in graph["nodes"] if n["kind"] == "object"]
        self.assertEqual(work["perspectives"], ["paper", "open-source"])
        self.assertEqual(work["categories"], ["机制", "对比"])
        self.assertIn("research-reports/agent-memory-architecture", work["themes"])
        self.assertEqual(graph["reports"][0]["objectIds"], ["demo"])

    def test_tree_index_joins_objects_without_copying_reports(self):
        self.registry()
        plan = "research-reports/agent/memory/architecture/plan.md"
        self.write(plan, "---\nschema_version: 3\nkind: research-plan\ntheme: agent-memory-architecture\n---\n# 架构\n")
        for char, topic, target in [("a", "memory/evaluation", "design"), ("b", "memory/architecture", "runtime")]:
            theme = "agent-" + topic.replace("/", "-")
            related = "[agent-memory-architecture]" if char == "a" else "[]"
            path = f"research-reports/agent/{topic}/demo__{target}__20261108-120000/report.md"
            self.write(path, f"""---
schema_version: 3
kind: research
report_id: report-{char * 32}
title: {target}
theme: {theme}
target: {target}
perspectives: [paper, open-source]
related_themes: {related}
items: [{{id: demo, name: Demo}}]
status: complete
revision: 1
created_at: '2026-11-08T12:00:00+08:00'
updated_at: '2026-11-08T12:00:00+08:00'
---
# {target}
""")
        manual = self.write("research-reports/agent/README.md", "# 保留内容\n")
        for _ in range(2):
            graph = self.build()
            self.assertEqual(graph["stats"]["reports"], 2)
            generate_artifacts(self.root, graph, "https://example.org", preview=False)
        objects = (self.root / "docs/indexes/objects.md").read_text(encoding="utf8")
        self.assertEqual(objects.count("### Demo"), 1)
        self.assertEqual(objects.count("/report.md"), 2)
        self.assertEqual(manual.read_text(encoding="utf8").count("# 保留内容"), 1)
        self.assertEqual(manual.read_text(encoding="utf8").count("/report.md"), 2)
        nested = (self.root / plan).with_name("README.md").read_text(encoding="utf8")
        self.assertIn("../evaluation/demo__design__", nested)
        self.assertIn("其他主题的关联成果", nested)
        self.assertIn("demo__runtime__", nested)

    def test_category_vocabulary_is_local_and_counts_plans_and_reports_separately(self):
        self.registry()
        base = "research-reports/agent/memory/architecture/"
        plan = """---
kind: research-plan
theme: agent-memory-architecture
created_by: {github: author, email: author@example.org}
updated_by: {github: editor, email: editor@example.org}
---
## 工作分类

| 工作分类 | 判断依据 |
| --- | --- |
| 检索 | 查找已有记忆 |
| 更新 | 修订记忆 |

## 对象与任务

| ID | 研究对象 | 对象 ID | 工作分类 |
| --- | --- | --- | --- |
| T001 | Demo | demo | 检索、更新 |
| T002 | Other | other | 检索 |
"""
        self.write(base + "plan.md", plan)
        file = base + "demo__20261108-120000/report.md"
        meta = dict(kind="research", report_id="report-" + "a"*32, title="Demo",
                    theme="agent-memory-architecture", target="demo", perspectives=["paper"],
                    items=[dict(id="demo", name="Demo")], categories=["更新"], status="complete",
                    created_by={"github": "report-author", "email": "author@example.org"},
                    updated_by={"github": "report-editor", "email": "editor@example.org"}, created_at="2026-11-08T12:00:00+08:00", updated_at="2026-11-08T12:00:00+08:00")
        self.write(file, f"---\n{json.dumps(meta)}\n---\n# Demo\n")
        graph = self.build()
        theme, = [n for n in graph["nodes"] if n["kind"] == "theme"]
        self.assertEqual(theme["createdBy"], {"github": "author", "email": "author@example.org"})
        self.assertEqual(theme["updatedBy"], {"github": "editor", "email": "editor@example.org"})
        self.assertNotIn("revision", theme)
        self.assertEqual(graph["reports"][0]["categories"], ["更新"])
        self.assertEqual(graph["reports"][0]["createdBy"]["github"], "report-author")
        self.assertEqual(graph["reports"][0]["updatedBy"]["github"], "report-editor")
        self.assertNotIn("researcher", graph["reports"][0])
        self.assertEqual(graph["planEntries"][0]["plannedCategories"], ["检索", "更新"])
        generate_artifacts(self.root, graph, "https://example.org", preview=False)
        overview = (self.root / "README.md").read_text(encoding="utf8")
        self.assertIn("report-author", overview)
        self.assertNotIn("report-editor", overview)
        summary = (self.root / base / "README.md").read_text(encoding="utf8")
        self.assertIn("| 检索 | 2 | 0 |", summary)
        self.assertIn("| 更新 | 1 | 1 |", summary)
        self.write(base + "plan.md", plan.replace("更新", "修订"))
        with self.assertRaisesRegex(ValueError, "未在本主题"):
            self.build()
        self.write(base + "plan.md", plan.replace("检索、更新", "未定义"))
        with self.assertRaisesRegex(ValueError, "T001"):
            self.build()

    def test_research_plan_requires_leaf_even_without_child_directories(self):
        self.registry()
        for header in ("", "---\nschema_version: 3\nkind: research-plan\ntheme: agent-memory\n---\n"):
            self.write("research-reports/agent/memory/plan.md", header + "# 记忆\n")
            with self.assertRaisesRegex(ValueError, "叶子主题"):
                self.build()

    def test_parent_navigation_retains_child_plan_and_parent_analysis(self):
        self.registry()
        self.write("analysis-reports/agent/memory/plan.md",
                   "---\nschema_version: 3\nkind: analysis-plan\ntheme: agent-memory\n---\n# 记忆分析\n")
        self.write("research-reports/agent/memory/architecture/plan.md",
                   "---\nschema_version: 3\nkind: research-plan\ntheme: agent-memory-architecture\n---\n# 记忆架构\n")
        graph = self.build()
        generate_artifacts(self.root, graph, "https://example.org", preview=False)
        parent = self.root / "research-reports/agent/memory"
        index = (parent / "README.md").read_text(encoding="utf8")
        self.assertIn("architecture/README.md", index)
        self.assertIn("architecture/plan.md", index)
        self.assertIn("analysis-reports/agent/memory/plan.md", index)
        self.assertNotIn("[调研计划](plan.md)", index)
        self.assertFalse((parent / "plan.md").exists())

    def test_new_plan_requires_matching_registered_path(self):
        self.registry()
        for version in ("schema_version: 3\n", ""):
            with self.subTest(version=version):
                self.write("research-reports/agent/plan.md",
                           f"---\n{version}kind: research-plan\ntheme: agent-memory\n---\n# 记忆\n")
                with self.assertRaisesRegex(ValueError, "Plan path"):
                    self.build()

    def dated_report(self, path, key="a", theme="agent-memory", updated="2026-11-08T12:00:00+08:00"):
        summary = {"report_id": "report-" + key * 32, "theme_id": theme,
                   "created_at": "2026-11-08T10:00:00+08:00", "updated_at": updated,
                   "items": [], "completion": "complete"}
        return self.write(path, "# 报告 " + key + "\n<!-- research-summary\n" + json.dumps(summary) + "\n-->\n")

    def test_registered_aliases_group_types_and_sort_reports_by_revision_time(self):
        self.registry()
        older = "research-reports/agent-memory/paper/one-20261108-120000/report.md"
        newer = "research-reports/agent-memory/open-source/two-20261109-120000/report.md"
        self.dated_report(older, theme="memory")
        self.dated_report(newer, key="b", updated="2026-11-09T12:00:00+08:00")
        graph = self.build()
        self.assertEqual(graph["stats"]["themes"], 1)
        self.assertEqual({report["themeId"] for report in graph["reports"]}, {"agent-memory"})
        self.assertEqual(graph["themeOverview"][0]["reportIds"], ["report:report-" + "b" * 32, "report:report-" + "a" * 32])
        update_readme(self.root, graph, "https://example.com/")
        text = (self.root / "README.md").read_text(encoding="utf8")
        self.assertIn("Agent / 记忆", text)
        self.assertLess(text.index(newer), text.index(older))
        self.assertNotIn("2026-11-09 12:00:00", text)

    def test_tree_reports_without_plan_distinguish_same_object_by_title(self):
        self.registry()
        for key, target in (("a", "design"), ("b", "runtime")):
            path = f"research-reports/agent/memory/architecture/demo__{target}__20261108-120000/report.md"
            meta = {"schema_version": 3, "kind": "research", "report_id": "report-" + key * 32,
                    "title": target, "theme": "agent-memory-architecture", "target": target, "perspectives": ["product"],
                    "items": [{"id": "demo", "name": "Demo"}], "status": "complete", "revision": 1,
                    "created_at": "2026-11-08T12:00:00+08:00", "updated_at": "2026-11-08T12:00:00+08:00"}
            self.write(path, f"---\n{json.dumps(meta)}\n---\n# {target}\n")
        works = [node for node in self.build()["nodes"] if node["kind"] == "object"]
        self.assertEqual({node["displayLabel"] for node in works}, {"design", "runtime"})
        self.assertTrue(all(node["objectIds"] == ["demo"] for node in works))

    def test_same_product_in_distinct_report_subjects_keeps_separate_work_ids(self):
        self.write("themes.yaml", json.dumps({"schema_version": 1, "themes": [
            {"id": "harness", "slug": "harness", "name": "Harness", "parent": None}]}))
        paths = []
        for key, subject in (("a", "codex__context-engineering"),
                             ("b", "codex__context-engineering__context-compaction"),
                             ("c", "codex--context-engineering"), ("d", "codex-context-engineering")):
            separator = "__" if key in ("a", "b") else "-"
            path = f"research-reports/harness/product/{subject}{separator}20261108-120000/report.md"
            summary = {"report_id": "report-" + key * 32, "theme_id": "harness",
                       "created_at": "2026-11-08T12:00:00+08:00", "updated_at": "2026-11-08T12:00:00+08:00",
                       "classification": {"type": "product", "theme": "harness", "target": subject},
                       "items": [{"id": "codex", "name": "Codex", "type": "product"}], "completion": "complete"}
            self.write(path, f"# {subject}\n\n<!-- research-summary\n{json.dumps(summary)}\n-->\n")
            paths.append(path)
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 1, "reports": 4, "types": 1, "objects": 4})
        self.assertEqual({node["id"] for node in graph["nodes"] if node["kind"] == "object"},
                         {"work:report-" + key * 32 for key in ("a", "b", "c", "d")})
        self.assertEqual({node["displayLabel"] for node in graph["nodes"] if node["kind"] == "object"}, {"codex"})
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        for path in paths:
            self.assertIn(path, content)

    def test_flat_analysis_and_root_level_plan_use_registered_theme(self):
        self.registry()
        self.dated_report("analysis-reports/agent-memory-architecture-20261108-120000/report.md", theme="agent-memory-architecture")
        self.write("analysis-reports/agent-memory-architecture.plan.md", "---\ntheme_id: agent-memory-architecture\n---\n# 分析计划\n")
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 1, "reports": 1, "types": 1, "objects": 1})
        self.assertEqual(graph["themeOverview"][0]["planPath"], "analysis-reports/agent-memory-architecture.plan.md")
        self.assertIn("Agent / 记忆 / 架构", graph["themeOverview"][0]["title"])

    def test_multilevel_analysis_names_and_plans_share_identity_with_legacy_names(self):
        self.registry()
        new = "analysis-reports/agent__memory__architecture__mechanisms__tradeoffs__20261108-120000/report.md"
        old = "analysis-reports/agent-memory-architecture-legacy-20261108-120000/report.md"
        # A report without a summary must still resolve to the deepest registered theme.
        self.write(new, "# 架构洞察\n\n分析正文。\n")
        self.write(old, "# 旧洞察\n\n分析正文。\n")
        plan = "analysis-reports/agent__memory__architecture.plan.md"
        self.write(plan, "# 分析计划\n")
        graph = self.build()
        self.assertEqual({report["themeId"] for report in graph["reports"]}, {"agent-memory-architecture"})
        self.assertEqual(graph["stats"]["themes"], 1)
        self.assertEqual(graph["themeOverview"][0]["planPath"], plan)
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        self.assertIn(new, content)
        self.assertIn(old, content)
        self.assertIn(plan, content)

    def test_stable_work_and_report_ids_survive_timestamp_directory_changes(self):
        self.registry()
        old = self.dated_report("analysis-reports/agent-memory__20261108-120000/report.md")
        before = self.build()
        self.dated_report("analysis-reports/agent-memory__20261109-120000/report.md", updated="2026-11-09T12:00:00+08:00")
        with self.assertRaisesRegex(ValueError, "Duplicate report identity"):
            self.build()
        # Exclude the old directory from tracked inputs, as after a Git rename.
        paths = {"themes.yaml", "analysis-reports/agent-memory__20261109-120000/report.md"}
        after = build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)
        self.assertEqual([n["id"] for n in before["nodes"]], [n["id"] for n in after["nodes"]])
        self.assertEqual(before["reports"][0]["id"], after["reports"][0]["id"])
        self.assertNotEqual(before["reports"][0]["path"], after["reports"][0]["path"])

    def test_untracked_registry_does_not_change_graph_fingerprint(self):
        self.report()
        paths = {"agents/paper/one/report.md"}
        before = build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)
        self.registry()
        after = build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)
        self.assertEqual(before, after)

    def test_untracked_malformed_flat_analysis_is_not_read(self):
        self.report()
        paths = {"agents/paper/one/report.md"}
        before = build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)
        self.write("analysis-reports/invalid-20261399-120000/report.md", "<!-- research-summary\n{broken\n-->\n")
        after = build_graph(self.root, "owner/repo", "feature/research", input_paths=paths)
        self.assertEqual(before, after)

    def test_mixed_summary_versions_keep_one_work_and_stable_identity(self):
        self.registry()
        directory = "research-reports/agent-memory/paper/one-20261108-120000/"
        main = self.dated_report(directory + "report.md")
        supplement = self.report(directory + "aaa-details.md")
        graph = self.build()
        works = [node for node in graph["nodes"] if node["kind"] == "object"]
        self.assertEqual(len(works), 1)
        self.assertEqual(works[0]["id"], "work:report-" + "a" * 32)
        self.assertEqual(works[0]["label"], "报告 a")
        self.assertEqual(len(works[0]["reportIds"]), 2)
        new_directory = directory.replace("20261108-120000", "20261109-120000")
        for file in (main, supplement):
            self.write(new_directory + file.name, file.read_text(encoding="utf8"))
        after = build_graph(self.root, "owner/repo", "feature/research", input_paths={
            "themes.yaml", new_directory + main.name, new_directory + supplement.name})
        self.assertEqual([node["id"] for node in after["nodes"] if node["kind"] == "object"], [works[0]["id"]])
        self.assertEqual(after["stats"]["objects"], 1)

    def test_legacy_theme_alias_is_shared_by_plan_and_both_old_report_layouts(self):
        self.registry()
        self.report("memory/paper/one/report.md")
        self.report("paper/memory/two/report.md")
        self.write("memory/plan.md", "# 计划\n\n## 成果索引\n\n[报告一](paper/one/report.md)\n[报告二](../paper/memory/two/report.md)\n")
        graph = self.build()
        self.assertEqual(graph["stats"]["themes"], 1)
        self.assertEqual({report["themeId"] for report in graph["reports"]}, {"agent-memory"})
        self.assertEqual(len(graph["themeOverview"]), 1)
        self.assertEqual(len(graph["themeOverview"][0]["reportIds"]), 2)
        update_readme(self.root, graph, "https://example.com/")
        readme = (self.root / "README.md").read_text(encoding="utf8")
        self.assertEqual(readme.count("](memory/paper/one/report.md)"), 1)
        self.assertEqual(readme.count("](paper/memory/two/report.md)"), 1)

    def test_custom_analysis_main_supplies_theme_and_title_to_legacy_supplement(self):
        self.registry()
        directory = "analysis-reports/agent-memory-architecture-insights-20261108-120000/"
        main = self.dated_report(directory + "insights.md")
        text = main.read_text(encoding="utf8")
        summary = json.loads(parse_markdown(text)["summaries"][0])
        summary["delivery"] = {"report": "insights.md"}
        main.write_text("# 主分析报告\n<!-- research-summary\n" + json.dumps(summary) + "\n-->\n", encoding="utf8")
        self.report(directory + "aaa-details.md")
        graph = self.build()
        self.assertEqual(graph["stats"]["themes"], 1)
        self.assertEqual(graph["stats"]["objects"], 1)
        work = next(node for node in graph["nodes"] if node["kind"] == "object")
        self.assertEqual(work["id"], "work:report-" + "a" * 32)
        self.assertEqual(work["label"], "主分析报告")
        self.assertEqual(work["path"], directory + "insights.md")
        self.assertEqual({report["themeId"] for report in graph["reports"]}, {"agent-memory"})

    def test_conflicting_stable_ids_in_one_delivery_are_rejected(self):
        self.registry()
        directory = "research-reports/agent-memory/paper/one-20261108-120000/"
        self.dated_report(directory + "report.md")
        self.dated_report(directory + "details.md", key="b")
        with self.assertRaisesRegex(ValueError, "Conflicting report identities"):
            self.build()

    def test_shared_report_and_independent_completion(self):
        self.report()
        self.plan("- T001、T002：[共同报告](paper/one/report.md)。")
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 1, "reports": 1, "types": 1, "objects": 2})
        self.assertEqual(graph["reports"][0]["status"], "partial")
        self.assertTrue(all(len(n["reportIds"]) == 1 for n in graph["nodes"] if n["kind"] == "object"))
        dependency = next(e for e in graph["edges"] if e["relation"] == "depends")
        self.assertEqual(dependency["source"], "work:agents:T001")
        self.assertEqual(dependency["target"], "work:agents:T002")

    def test_does_not_scan_archives_references_or_temp(self):
        self.report()
        self.report("agents/paper/.tmp/report.md")
        self.report("agents/paper/references/report.md")
        self.write("agents/paper/one/references/copied.md", "# 原始文章")
        self.write("agents/archive/plan.md", "invalid: [")
        self.plan()
        graph = self.build()
        self.assertEqual(graph["stats"]["reports"], 1)
        self.assertEqual(graph["stats"]["themes"], 1)

    def test_analysis_and_survey_use_distinct_types_and_topic_is_not_indexed(self):
        self.report("agents/paper/survey-memory/report.md")
        self.report("agents/analysis/memory-selection/report.md")
        self.report("agents/topic/removed-category/report.md")
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 1, "reports": 2, "types": 2, "objects": 2})
        self.assertEqual({n["type"] for n in graph["nodes"] if n["kind"] == "object"}, {"paper", "analysis"})
        self.assertEqual(graph["types"]["analysis"], "分析洞察")
        self.assertNotIn("topic", graph["types"])

    def test_report_roots_keep_plans_and_work_ids_separate_and_allow_cross_citations(self):
        research = "research-reports/memory/paper/survey-memory/report.md"
        analysis = "analysis-reports/memory/analysis/architecture/report.md"
        self.report(research)
        self.write(analysis, "# 洞察\n\n[依据](../../../../research-reports/memory/paper/survey-memory/report.md)\n")
        for group, category, target in (("research-reports", "paper", "survey-memory"),
                                        ("analysis-reports", "analysis", "architecture")):
            self.write(f"{group}/memory/plan.md", f"""---
theme_id: memory
---
# 记忆
## 对象与任务
| ID | 类型／对象 | 状态 |
| --- | --- | --- |
| T001 | {category}／示例 | done |
## 成果索引
T001：[实际成果]({category}/{target}/report.md)
""")
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 2, "reports": 2, "types": 2, "objects": 2})
        works = {n["id"]: n for n in graph["nodes"] if n["kind"] == "object"}
        self.assertEqual(works["work:research-reports/memory:T001"]["reportIds"], ["report:" + research])
        self.assertEqual(works["work:analysis-reports/memory:T001"]["reportIds"], ["report:" + analysis])
        self.assertEqual(resolve_link(self.root, self.root / analysis,
                                     "../../../../research-reports/memory/paper/survey-memory/report.md"), research)
        self.assertEqual({row["planPath"] for row in graph["themeOverview"]},
                         {"research-reports/memory/plan.md", "analysis-reports/memory/plan.md"})

    def test_report_root_readmes_and_wrong_root_types_do_not_become_reports(self):
        self.write("research-reports/README.md", "# 调研报告\n")
        self.write("analysis-reports/README.md", "# 分析洞察报告\n")
        self.report("research-reports/memory/analysis/wrong/report.md")
        self.report("analysis-reports/memory/paper/wrong/report.md")
        self.report("research-reports/memory/paper/survey-memory/report.md")
        graph = self.build()
        self.assertEqual(graph["stats"]["reports"], 1)
        self.assertEqual(graph["stats"]["themes"], 1)

    def test_only_explicit_report_links_and_not_code_links(self):
        self.report()
        self.report("agents/product/two/report.md", run="different")
        self.plan("""- T001：[一](paper/one/report.md)。
- T002：[二](product/two/report.md)。

```markdown
T002 [不算引用](paper/one/report.md)
```
""")
        graph = self.build()
        links = {(n["id"], r) for n in graph["nodes"] if n["kind"] == "object" for r in n["reportIds"]}
        self.assertEqual(links, {("work:agents:T001", "report:agents/paper/one/report.md"),
                                 ("work:agents:T002", "report:agents/product/two/report.md")})

    def test_table_result_links_keep_their_own_task_row(self):
        self.report()
        self.report("agents/paper/two/report.md", run="run-2")
        self.plan("""| 任务 | 报告 |
| --- | --- |
| T001 | [一](paper/one/report.md) |
| T002 | [二](paper/two/report.md) |
""")
        graph = self.build()
        produced = {(n["id"], r) for n in graph["nodes"] if n["kind"] == "object" for r in n["reportIds"]}
        self.assertEqual(len(produced), 2)
        self.assertNotIn(("work:agents:T002", "report:agents/paper/one/report.md"), produced)

    def test_candidate_names_do_not_merge_distinct_research_works(self):
        items = [{"id": "x", "name": "Shared", "type": "paper"}]
        self.report(items=items)
        self.report("second/paper/two/report.md", items=items)
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        self.assertEqual(graph["stats"]["reports"], 2)
        obj = next(n for n in graph["nodes"] if n["kind"] == "object")
        self.assertEqual(len(obj["reportIds"]), 1)
        self.assertNotEqual(obj["label"], "Shared")

    def test_work_ids_are_scoped_to_their_theme(self):
        self.report(items=[{"name": "X", "type": "product"}, {"name": "X", "type": "open-source"}])
        self.plan("T001：[实际成果](paper/one/report.md)")
        self.write("second/plan.md", "---\ntheme_id: second\n---\n# 另一主题\n## 对象与任务\n| ID | 状态 |\n| --- | --- |\n| T001 | planned |\n")
        self.report("second/paper/one/report.md")
        with (self.root / "second/plan.md").open("a", encoding="utf-8") as plan:
            plan.write("\n## 成果索引\n\nT001：[成果](paper/one/report.md)\n")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        self.assertTrue({"work:agents:T001", "work:second:T001"}.issubset({n["id"] for n in graph["nodes"]}))

    def test_report_to_report_links_and_encoded_paths(self):
        self.report()
        target = self.report("agents/paper/报告 二/report.md")
        self.write("agents/paper/one/report.md", "# 一\n\n[引用](../%E6%8A%A5%E5%91%8A%20%E4%BA%8C/report.md#结论)\n")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        self.assertTrue(all(n["kind"] in {"theme", "object"} for n in graph["nodes"]))
        self.assertEqual(resolve_link(self.root, self.root / "agents/paper/one/report.md", "../%E6%8A%A5%E5%91%8A%20%E4%BA%8C/report.md"), target.relative_to(self.root).as_posix())

    def test_reference_links_resolve_but_external_or_escape_links_do_not(self):
        self.report()
        source = self.root / "agents/plan.md"
        self.assertIsNone(resolve_link(self.root, source, "https://example.com/report.md"))
        self.assertIsNone(resolve_link(self.root, source, "../../../../outside.md"))
        self.plan("T001 [成果][result]\n\n[result]: paper/one/report.md\n")
        self.assertTrue(any(n.get("taskId") == "T001" and n["reportIds"] for n in self.build()["nodes"] if n["kind"] == "object"))

    def test_deterministic_data_and_current_branch_urls(self):
        self.report()
        self.plan()
        one, two = self.build(), self.build()
        self.assertEqual(one, two)
        self.assertTrue(all("feature%2Fresearch/" in n["url"] for n in one["nodes"]))
        self.assertTrue(all(0 <= n["x"] <= 1 and 0 <= n["y"] <= 1 for n in one["nodes"]))
        self.assertEqual(one["updatedAt"], "2026-11-06")

    def test_changed_input_changes_fingerprint(self):
        path = self.report()
        one = self.build()
        path.write_text("# 新标题\n", encoding="utf-8")
        self.assertNotEqual(one["fingerprint"], self.build()["fingerprint"])

    def test_invalid_summary_fails_instead_of_silently_losing_data(self):
        self.write("agents/paper/one/report.md", "# 报告\n<!-- research-summary\n{invalid}\n-->")
        with self.assertRaisesRegex(ValueError, "research-summary"):
            self.build()

    def test_summary_examples_in_code_are_not_metadata(self):
        self.write("agents/paper/one/report.md", '# 报告\n\n```markdown\n<!-- research-summary\n{"completion":"complete","items":[{"name":"fake"}]}\n-->\n```\n')
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 1)
        self.assertFalse(any(n["label"] == "fake" for n in graph["nodes"]))
        report = graph["reports"][0]
        self.assertEqual(report["status"], "unknown")

    def test_duplicate_summary_fails(self):
        path = self.report()
        path.write_text(path.read_text(encoding="utf-8") + '\n<!-- research-summary\n{"completion":"complete"}\n-->\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.build()

    def test_missing_plan_and_empty_repository_are_supported(self):
        self.assertEqual(self.build()["stats"]["reports"], 0)
        self.report()
        graph = self.build()
        theme = next(n for n in graph["nodes"] if n["kind"] == "theme")
        self.assertTrue(theme["inferredFromDirectory"])
        self.assertEqual(theme["status"], "unknown")

    def test_readme_is_idempotent_and_preserves_manual_sections(self):
        self.report()
        graph = self.build()
        self.write("README.md", "# 人工说明\n\n" + START + "\n旧内容\n" + END + "\n\n## 手工维护\n保留\n")
        update_readme(self.root, graph, "https://example.com/")
        one = (self.root / "README.md").read_bytes()
        update_readme(self.root, graph, "https://example.com/")
        self.assertEqual(one, (self.root / "README.md").read_bytes())
        self.assertIn("## 手工维护\n保留", one.decode())
        self.assertNotIn("旧内容", one.decode())

    def test_removing_readme_work_index_preserves_graph_work_nodes_and_dependencies(self):
        self.plan("T001：[成果](paper/one/report.md)")
        self.report()
        graph = self.build()
        before = deepcopy(graph)
        self.write("README.md", "# 人工说明\n\n" + START + "\n## 调研工作索引\n旧工作表\n" + END + "\n")
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        self.assertNotIn("## 调研工作索引", content)
        self.assertNotIn("旧工作表", content)
        headings = ("调研报告总览", "分析洞察报告总览", "调研与分析计划总览", "调研图谱")
        positions = [content.index("## " + heading + "\n") for heading in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("[在线图谱](https://example.com/)", content)
        self.assertIn("[![调研图谱动态预览](docs/research-graph/preview.gif)](https://example.com/)", content)
        self.assertEqual(graph, before)
        self.assertEqual(self.build(), before)
        works = {node["taskId"]: node for node in graph["nodes"] if node["kind"] == "object"}
        self.assertEqual(set(works), {"T001"})
        self.assertEqual(works["T001"]["reportIds"], ["report:agents/paper/one/report.md"])
        self.assertFalse(any(edge["relation"] == "depends" for edge in graph["edges"]))

    def test_readme_separates_research_and_analysis_reports(self):
        self.report("research-reports/memory/paper/survey-memory/report.md")
        self.write("analysis-reports/memory/analysis/architecture/report.md", """---
researcher: 洞察贡献者
---
# 架构洞察报告
""")
        self.write("analysis-reports/memory/plan.md", """---
theme_id: memory
status: active
---
# 架构洞察
## 下一步
补充反例。
""")
        update_readme(self.root, self.build(), "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        research = content.split("## 调研报告总览\n", 1)[1].split("## 分析洞察报告总览\n", 1)[0]
        analysis = content.split("## 分析洞察报告总览\n", 1)[1].split("### 分析洞察报告排名\n", 1)[0]
        self.assertIn("research-reports/memory/paper/survey-memory/report.md", research)
        self.assertNotIn("analysis-reports/", research)
        self.assertEqual(analysis.strip().splitlines(), [
            "| 主题 | 分析洞察报告 | 贡献者 |",
            "| --- | --- | --- |",
            "| 架构洞察 | [架构洞察报告](analysis-reports/memory/analysis/architecture/report.md) | 洞察贡献者 |",
        ])

    def test_readme_lists_analysis_plan_outside_empty_report_overview(self):
        self.write("analysis-reports/memory/plan.md", "# 分析计划\n")
        update_readme(self.root, self.build(), "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        research = content.split("## 调研报告总览\n", 1)[1].split("## 分析洞察报告总览\n", 1)[0]
        analysis = content.split("## 分析洞察报告总览\n", 1)[1].split("### 分析洞察报告排名\n", 1)[0]
        self.assertIn("暂无调研报告。", research)
        self.assertIn("[分析计划](analysis-reports/memory/plan.md)", content)
        self.assertEqual(analysis.strip(), "暂无分析洞察报告。")

    def test_readme_ranks_contributors_by_signed_reports_across_both_categories(self):
        for name, researcher in (("one", "Mei"), ("two", "Chen"), ("three", "Chen"),
                                 ("four", "An"), ("five", "未记录")):
            self.write(f"research-reports/memory/paper/{name}/report.md",
                       f"---\nresearcher: {researcher}\n---\n# {name}\n")
        self.write("analysis-reports/memory/analysis/insights/report.md",
                   "---\nresearcher: Mei\n---\n# 洞察\n")
        self.write("analysis-reports/memory/analysis/comparison/report.md",
                   "---\nresearcher: Bo\n---\n# 对比\n")
        self.report("research-reports/memory/paper/unsigned/report.md")
        update_readme(self.root, self.build(), "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        research = content.split("## 调研报告总览\n", 1)[1].split("## 分析洞察报告总览\n", 1)[0]
        analysis = content.split("## 分析洞察报告总览\n", 1)[1].split("## 调研与分析计划总览\n", 1)[0]
        self.assertNotIn("\n## 贡献者排名\n", content)
        self.assertNotIn("### 综合排名", content)
        self.assertEqual(research.split("### 调研报告排名\n", 1)[1].strip().splitlines(), [
            "| 排名 | 贡献者 | 报告数 |",
            "| --- | --- | --- |",
            "| 1 | Chen | 2 |",
            "| 2 | An | 1 |",
            "| 2 | Mei | 1 |",
        ])
        self.assertEqual(analysis.split("### 分析洞察报告排名\n", 1)[1].strip().splitlines(), [
            "| 排名 | 贡献者 | 报告数 |",
            "| --- | --- | --- |",
            "| 1 | Bo | 1 |",
            "| 1 | Mei | 1 |",
        ])

    def test_readme_partitions_legacy_mixed_theme_reports(self):
        self.report("agents/paper/one/report.md")
        self.report("agents/analysis/insights/report.md")
        update_readme(self.root, self.build(), "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        research = content.split("## 调研报告总览\n", 1)[1].split("## 分析洞察报告总览\n", 1)[0]
        analysis = content.split("## 分析洞察报告总览\n", 1)[1].split("## 调研与分析计划总览\n", 1)[0]
        self.assertIn("agents/paper/one/report.md", research)
        self.assertNotIn("agents/analysis/insights/report.md", research)
        self.assertIn("agents/analysis/insights/report.md", analysis)
        self.assertNotIn("agents/paper/one/report.md", analysis)

    def test_readme_lists_both_plan_roots_without_requiring_reports(self):
        for group, status in (("research-reports", "draft"), ("analysis-reports", "paused")):
            self.write(f"{group}/memory/plan.md", f"""---
theme_id: memory
status: {status}
---
# 记忆计划
""")
        self.report("standalone/paper/one/report.md")
        graph = self.build()
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        plans = content.split("## 调研与分析计划总览\n", 1)[1].split("## 调研图谱\n", 1)[0]
        self.assertEqual(plans.strip().splitlines(), [
            "| 主题计划 | 类别 | 状态 |",
            "| --- | --- | --- |",
            "| [记忆计划](research-reports/memory/plan.md) | 调研 | 草案 |",
            "| [记忆计划](analysis-reports/memory/plan.md) | 分析洞察 | 暂停 |",
        ])
        update_readme(self.root, graph, "https://example.com/")
        self.assertEqual(content, (self.root / "README.md").read_text(encoding="utf8"))

    def test_readme_lists_a_shared_legacy_plan_once(self):
        self.plan()
        self.report("agents/paper/one/report.md")
        self.report("agents/analysis/insights/report.md")
        update_readme(self.root, self.build(), "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf8")
        plans = content.split("## 调研与分析计划总览\n", 1)[1].split("## 调研图谱\n", 1)[0]
        self.assertEqual(plans.count("](agents/plan.md)"), 1)
        self.assertIn("调研／分析洞察", plans)

    def test_invalid_readme_markers_fail(self):
        self.write("README.md", START)
        with self.assertRaisesRegex(ValueError, "markers"):
            update_readme(self.root, self.build(), "https://example.com/")

    def test_missing_prerequisite_is_reported_not_invented(self):
        path = self.plan()
        path.write_text(path.read_text(encoding="utf-8").replace("| T001 | blocked", "| T999 | blocked"), encoding="utf-8")
        graph = self.build()
        self.assertEqual(len(graph["warnings"]), 1)
        self.assertFalse(any(e["relation"] == "depends" for e in graph["edges"]))

    def test_untracked_files_are_not_default_inputs(self):
        self.report()
        self.plan()
        with patch("research_graph.tracked_inputs", return_value=set()):
            graph = build_graph(self.root, "owner/repo", "branch")
        self.assertEqual(graph["nodes"], [])
        self.assertEqual(graph["reports"], [])

    def test_explicit_skill_exclusions_apply_to_tracked_inputs(self):
        self.report()
        self.plan()
        self.write(".research-graph.json", json.dumps({"schema_version": 1, "exclude_paths": ["agents/plan.md", "agents/paper/one/**"]}))
        self.assertEqual(self.build()["nodes"], [])

    def test_no_forced_type_layer_and_no_report_or_task_nodes(self):
        self.plan("T001：[实际成果](paper/one/report.md)")
        self.report(items=[{"name": "Candidate", "type": "product"}])
        graph = self.build()
        self.assertEqual({n["kind"] for n in graph["nodes"]}, {"theme", "object"})
        works = [n for n in graph["nodes"] if n["kind"] == "object"]
        self.assertEqual({n["label"] for n in works}, {"分析方法"})
        self.assertTrue(all(n["type"] == "paper" for n in works))

    def test_multiple_reports_in_same_directory_are_one_work(self):
        self.report()
        self.report("agents/paper/one/details.md")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 1)
        self.assertEqual(graph["stats"]["reports"], 2)

    def test_plan_only_objects_and_themes_are_hidden_from_graph_and_counts(self):
        self.plan("T001：[已有成果](paper/one/report.md)")
        self.report()
        self.write("planned/plan.md", "# 待调研主题\n\n## 对象与任务\n| ID | 类型／对象 |\n| --- | --- |\n| T001 | product／待调研产品 |\n")
        graph = self.build()
        self.assertEqual(graph["stats"], {"themes": 1, "types": 1, "objects": 1, "reports": 1})
        ids = {node["id"] for node in graph["nodes"]}
        self.assertEqual(ids, {"theme:agents", "work:agents:T001"})
        self.assertTrue(all(edge["source"] in ids and edge["target"] in ids for edge in graph["edges"]))
        self.assertTrue(all(node["reportIds"] for node in graph["nodes"] if node["kind"] == "object"))
        update_readme(self.root, graph, "https://example.com/")
        self.assertIn("planned/plan.md", (self.root / "README.md").read_text(encoding="utf-8"))

    def test_repository_with_only_plans_has_empty_graph_and_zero_counts(self):
        self.plan()
        graph = self.build()
        self.assertEqual(graph["nodes"], [])
        self.assertEqual(graph["edges"], [])
        self.assertEqual(graph["stats"], {"themes": 0, "types": 0, "objects": 0, "reports": 0})
        self.assertEqual(len(graph["themeOverview"]), 1)

    def test_empty_state_has_no_demo_nodes(self):
        graph = self.build()
        self.assertEqual(graph["nodes"], [])
        self.assertEqual(graph["edges"], [])
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("暂无调研报告。", content)
        self.assertIn("## 分析洞察报告总览", content)
        self.assertIn("暂无分析洞察报告。", content)
        self.assertIn("## 调研与分析计划总览", content)
        self.assertIn("暂无主题计划。", content)
        self.assertIn("### 调研报告排名\n\n暂无已署名的调研报告。", content)
        self.assertIn("### 分析洞察报告排名\n\n暂无已署名的分析洞察报告。", content)

    def test_readme_research_overview_shows_only_theme_report_and_contributor(self):
        self.report(completion="partial")
        path = self.plan("- T001、T002：[共同报告](paper/one/report.md)。")
        path.write_text(path.read_text(encoding="utf-8") + """
## 缺口与下一步
| 问题／任务 | 缺口或阻碍 | 影响 | 下一步／恢复条件 |
| --- | --- | --- | --- |
| Q001／T001 | 缺少复现 | 尚不能定论 | 补查独立复现 |
""", encoding="utf-8")
        graph = self.build()
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf-8")
        research = content.split("## 调研报告总览\n", 1)[1].split("### 调研报告排名\n", 1)[0]
        self.assertEqual(research.strip().splitlines(), [
            "| 主题 | 调研报告 | 贡献者 |",
            "| --- | --- | --- |",
            "| 智能体 | [报告一](agents/paper/one/report.md) | — |",
        ])
        self.assertIn("| [智能体](agents/plan.md) | 调研 | 进行中 |", content)
        self.assertEqual(graph["themeOverview"][0]["status"], "active")
        self.assertEqual(graph["themeOverview"][0]["nextSteps"], ["Q001／T001：补查独立复现"])

    def test_readme_keeps_archived_plan_outside_report_overview(self):
        self.plan(status="archived")
        self.write("agents/archive/plan.md", "# 不应新增主题")
        graph = self.build()
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertEqual(len(graph["themeOverview"]), 1)
        self.assertIn("| [智能体](agents/plan.md) | 调研 | 已归档 |", content)
        research = content.split("## 调研报告总览\n", 1)[1].split("### 调研报告排名\n", 1)[0]
        self.assertEqual(research.strip(), "暂无调研报告。")

    def test_task_heading_preserves_work_results_and_next_steps(self):
        self.report()
        for heading in ("对象与任务", "调研任务", "对象与任务（含下一步）"):
            with self.subTest(heading=heading):
                self.write("agents/plan.md", f"""# 计划
## 核心问题
| ID | 主题共同研究问题 |
| --- | --- |

## {heading}
| ID | 类型／对象 | 实际成果 | 缺口与下一步 |
| --- | --- | --- | --- |
| T001 | paper／甲 | [报告一](paper/one/report.md) | 补查公开源码 |
""")
                graph = self.build()
                task, = (node for node in graph["nodes"] if node.get("taskId") == "T001")
                self.assertEqual(task["reportIds"], ["report:agents/paper/one/report.md"])
                self.assertEqual(graph["themeOverview"][0]["nextSteps"], ["补查公开源码"])

    def test_next_steps_support_prose_and_lists(self):
        self.write("analysis-reports/memory.plan.md",
                   "# 分析计划\n\n## 下一步\n\n先核对 A | B，再继续研究。\n\n- 补查数据来源\n")
        graph = self.build()
        self.assertEqual(graph["themeOverview"][0]["nextSteps"], ["先核对 A | B，再继续研究。", "补查数据来源"])

    def test_report_only_theme_has_no_fake_plan_link(self):
        self.report()
        graph = self.build()
        self.assertIsNone(graph["themeOverview"][0]["planPath"])
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("| agents | [报告一](agents/paper/one/report.md) | — |", content)
        self.assertIn("暂无主题计划。", content)

    def test_graph_uses_tracked_report_metadata_file(self):
        report = self.write("agents/paper/one/report.md", "# 报告一\n\n> 调研状态：部分完成\n>\n> 采用版本：v1\n")
        metadata = report.with_suffix(".meta.json")
        report_id = "report-" + "a" * 32
        metadata.write_text(json.dumps({"report_id": report_id, "completion": "partial",
                                        "researcher": "调研员甲 | 调研员乙"}), encoding="utf-8")
        paths = {path.relative_to(self.root).as_posix() for path in (report, metadata)}
        graph = build_graph(self.root, "owner/repo", "main", input_paths=paths)
        self.assertEqual(graph["reports"][0]["id"], "report:" + report_id)
        self.assertEqual(graph["reports"][0]["status"], "partial")
        update_readme(self.root, graph, "https://example.com/")
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("| agents | [报告一](agents/paper/one/report.md) | 调研员甲 &#124; 调研员乙 |", content)
        with self.assertRaisesRegex(ValueError, "Missing tracked report metadata: .*report.meta.json"):
            build_graph(self.root, "owner/repo", "main", input_paths={report.relative_to(self.root).as_posix()})

    def test_local_review_has_its_own_status_without_changing_plan_task_status(self):
        report = self.report(completion="complete")
        text = report.read_text(encoding="utf-8").replace('"completion": "complete"', '"completion": "complete", "update": {"sections": ["## 分析"]}')
        report.write_text(text, encoding="utf-8")
        self.plan("T001：[实际成果](paper/one/report.md)")
        graph = self.build()
        self.assertEqual(graph["reports"][0]["status"], "review_complete")
        self.assertEqual(graph["reports"][0]["statusLabel"], "局部复查完成")
        task = next(node for node in graph["nodes"] if node.get("taskId") == "T001")
        self.assertEqual(task["status"], "done")

    def test_reference_in_next_steps_is_not_a_delivered_result(self):
        self.report()
        path = self.plan("T001：[实际成果](paper/one/report.md)")
        path.write_text(path.read_text(encoding="utf-8") + "\n## 缺口与下一步\n\nT002 后续需参考[已有报告](paper/one/report.md)，尚未产出成果。\n", encoding="utf-8")
        works = {n["taskId"]: n for n in self.build()["nodes"] if n.get("taskId")}
        self.assertEqual(len(works["T001"]["reportIds"]), 1)
        self.assertNotIn("T002", works)

    def test_same_run_id_is_not_proof_of_delivery(self):
        self.report()
        self.plan()
        self.assertFalse(any(n.get("taskId") == "T001" for n in self.build()["nodes"]))
        self.assertEqual(self.build()["stats"]["reports"], 1)

    def test_explicit_actual_report_field_and_reference_columns(self):
        self.report()
        path = self.plan()
        path.write_text(path.read_text(encoding="utf-8") + """
## 执行记录
| 工作 ID | 参考报告 | 预期报告 | 前置任务 | 实际报告 |
| --- | --- | --- | --- | --- |
| T002 | [参考](paper/one/report.md) | [计划](paper/one/report.md) | T001 | [交付](paper/one/report.md) |
""", encoding="utf-8")
        works = {n["taskId"]: n for n in self.build()["nodes"] if n.get("taskId")}
        self.assertNotIn("T001", works)
        self.assertEqual(len(works["T002"]["reportIds"]), 1)

    def test_reference_subsection_within_results_is_not_a_result(self):
        self.report()
        self.plan("### 参考资料\n\nT002 参考[已有报告](paper/one/report.md)")
        self.assertTrue(all(not n["reportIds"] for n in self.build()["nodes"] if n.get("taskId")))

    def test_nested_result_sections_and_explicit_prose_field(self):
        self.report()
        self.plan("### 第一轮\n\nT001：[成果](paper/one/report.md)\n\n## 执行记录\n\n实际报告：T002 [成果](paper/one/report.md)")
        self.assertTrue(all(len(n["reportIds"]) == 1 for n in self.build()["nodes"] if n.get("taskId")))

    def test_nested_next_steps_keep_source_order_and_stop_at_peer_heading(self):
        parsed = parse_markdown("""# 计划
## 缺口与下一步
先整理证据。
### 本周
- 启动验证
#### 验证后
| 工作 | 下一步／恢复条件 |
| --- | --- |
| T001 | 核对结果 |
### 下周
- 更新报告
## 变更记录
- 不应出现在下一步
""")
        self.assertEqual(next_steps(parsed), ["先整理证据。", "启动验证", "T001：核对结果", "更新报告"])

    def test_separate_next_step_sections_do_not_absorb_unrelated_sections(self):
        parsed = parse_markdown("## 下一步\n\n### 本周\n\n- 阅读论文\n\n## 其他\n\n### 本周\n\n- 不属于下一步\n\n## 后续下一步\n\n- 验证方法\n")
        self.assertEqual(next_steps(parsed), ["阅读论文", "验证方法"])

    def published_files(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and ".tmp" not in p.relative_to(self.root).parts}

    def seed_artifacts(self):
        for rel in ("graph.json", "graph-data.js", ".nojekyll", "preview.gif", "preview.png"):
            self.write("docs/research-graph/" + rel, "old-" + rel)
        self.write("README.md", "# 人工说明\n\n" + START + "\n旧总览\n" + END + "\n\n保留手工内容\n")

    def test_invalid_readme_preserves_all_published_artifacts(self):
        self.seed_artifacts()
        self.write("README.md", START + "\n未配对标记\n")
        graph, before = self.build(), self.published_files()
        with self.assertRaisesRegex(ValueError, "markers"):
            generate_artifacts(self.root, graph, "https://example.com/")
        self.assertEqual(self.published_files(), before)

    def test_render_failure_preserves_all_published_artifacts(self):
        self.seed_artifacts()
        graph, before = self.build(), self.published_files()
        with patch("research_graph_preview.render_preview", side_effect=RuntimeError("font unavailable")):
            with self.assertRaisesRegex(RuntimeError, "font unavailable"):
                generate_artifacts(self.root, graph, "https://example.com/")
        self.assertEqual(self.published_files(), before)

    def test_corrupt_preview_is_rejected_before_publication(self):
        self.seed_artifacts()
        graph, before = self.build(), self.published_files()
        def bad_preview(graph, output):
            (output / "preview.gif").write_bytes(b"not an image")
            (output / "preview.png").write_bytes(b"not an image")
        with patch("research_graph_preview.render_preview", side_effect=bad_preview):
            with self.assertRaises(OSError):
                generate_artifacts(self.root, graph, "https://example.com/")
        self.assertEqual(self.published_files(), before)

    def test_replace_failure_restores_old_files(self):
        self.seed_artifacts()
        graph, before = self.build(), self.published_files()
        original_replace = delivery.replace_file
        def fail_readme(source, target):
            if "new" in source.parts and target.name == "README.md":
                raise PermissionError("target locked")
            original_replace(source, target)
        with patch.object(delivery, "replace_file", side_effect=fail_readme):
            with self.assertRaisesRegex(PermissionError, "target locked"):
                generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        self.assertEqual(self.published_files(), before)

    def test_replace_failure_removes_newly_created_files(self):
        graph, before = self.build(), self.published_files()
        original_replace = delivery.replace_file
        def fail_readme(source, target):
            if target.name == "README.md":
                raise PermissionError("target locked")
            original_replace(source, target)
        with patch.object(delivery, "replace_file", side_effect=fail_readme):
            with self.assertRaises(PermissionError):
                generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        self.assertEqual(self.published_files(), before)

    def test_rollback_failure_keeps_recoverable_originals(self):
        self.seed_artifacts()
        graph = self.build()
        original = (self.root / "docs/research-graph/graph.json").read_bytes()
        original_replace = delivery.replace_file
        def fail_write_and_restore(source, target):
            if target.name == "README.md" or "backup" in source.parts:
                raise PermissionError("restore also locked")
            original_replace(source, target)
        with patch.object(delivery, "replace_file", side_effect=fail_write_and_restore):
            with self.assertRaisesRegex(delivery.ArtifactRollbackError, "originals retained"):
                generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        stages = list((self.root / ".tmp/research-graph").glob("build-*"))
        self.assertEqual(len(stages), 1)
        self.assertEqual((stages[0] / "backup/docs/research-graph/graph.json").read_bytes(), original)
        self.assertTrue((stages[0] / "transaction.json").is_file())

    def test_bundle_success_preserves_manual_text_and_is_idempotent(self):
        self.seed_artifacts()
        graph = self.build()
        generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        data = json.loads((self.root / "docs/research-graph/graph.json").read_text(encoding="utf-8"))
        self.assertEqual(data, graph)
        self.assertIn("保留手工内容", (self.root / "README.md").read_text(encoding="utf-8"))
        before = {p: (self.root / p).stat().st_mtime_ns for p in self.published_files()}
        generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        self.assertEqual(before, {p: (self.root / p).stat().st_mtime_ns for p in self.published_files()})
        self.assertFalse(list((self.root / ".tmp/research-graph").glob("build-*")))

    def test_concurrent_manual_readme_edit_is_not_overwritten(self):
        self.seed_artifacts()
        graph = self.build()
        old_data = (self.root / "docs/research-graph/graph.json").read_bytes()
        original_update = update_readme
        def edit_during_prepare(stage, data, url):
            original_update(stage, data, url)
            (self.root / "README.md").write_text("并行编辑的人工内容\n", encoding="utf-8")
        with patch("research_graph.update_readme", side_effect=edit_during_prepare):
            with self.assertRaisesRegex(RuntimeError, "changed during generation"):
                generate_artifacts(self.root, graph, "https://example.com/", preview=False)
        self.assertEqual((self.root / "docs/research-graph/graph.json").read_bytes(), old_data)
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "并行编辑的人工内容\n")

    def test_plan_node_display_labels_keep_task_details_separate(self):
        self.registry()
        self.write("research-reports/agent__memory/plan.md", """# 记忆调研计划
## 对象与任务
| ID | 类型／对象 | 对象 ID | 本次目标 |
| --- | --- | --- | --- |
| T001 | product／某产品 | `memory-tool` | 分析工具的扩展机制 |
| T002 | paper／某论文 | | 比较论文的实验条件 |
""")
        self.report("research-reports/agent__memory/paper/one/report.md")
        with (self.root / "research-reports/agent__memory/plan.md").open("a", encoding="utf-8") as plan:
            plan.write("\n## 成果索引\n\nT001、T002：[成果](paper/one/report.md)\n")
        nodes = {node["id"]: node for node in self.build()["nodes"]}
        self.assertEqual(nodes["theme:research-reports/agent-memory"]["displayLabel"], "Agent / 记忆")
        first = nodes["work:research-reports/agent-memory:T001"]
        self.assertEqual(first["displayLabel"], "memory-tool")
        self.assertEqual(first["label"], "分析工具的扩展机制")
        self.assertEqual(nodes["work:research-reports/agent-memory:T002"]["displayLabel"], "T002")

    def test_publication_manifest_binds_version_and_all_asset_bytes(self):
        site = self.root / "docs/research-graph"
        for name in ASSETS:
            self.write("docs/research-graph/" + name, "asset: " + name)
        graph = self.build()
        self.write("docs/research-graph/graph.json", json.dumps(graph))
        manifest = publication_manifest(site, "a" * 40, "b" * 40)
        self.assertEqual(manifest["sourceCommit"], "a" * 40)
        self.assertEqual(manifest["artifactCommit"], "b" * 40)
        self.assertEqual(manifest["fingerprint"], graph["fingerprint"])
        self.assertEqual(set(manifest["assets"]), set(ASSETS))
        for name in ASSETS:
            self.assertEqual(manifest["assets"][name], hashlib.sha256((site / name).read_bytes()).hexdigest())
        with self.assertRaisesRegex(ValueError, "Full Git commit"):
            publication_manifest(site, "short", "b" * 40)

    def test_identity_column_aliases_exclude_dependency_and_reference_ids(self):
        for identity in ("ID", "工作 ID", "任务编号", "调研工作ID", "任务／对象 ID", "工作 ＩＤ"):
            for reference in ("前置任务 ID", "依赖工作ID", "参考任务ID", "后续工作 ID", "任务ID（前置）"):
                with self.subTest(identity=identity, reference=reference):
                    self.assertEqual(work_ids([reference, identity], ["T001", "T002"]), ["T002"])
        self.assertEqual(work_ids(["关联工作 ID"], ["T001、T002"]), ["T001", "T002"])

    def test_dependency_id_column_does_not_own_an_actual_report(self):
        self.report()
        self.plan("""| 前置任务 ID | 工作 ID | 参考工作 ID | 实际报告 |
| --- | --- | --- | --- |
| T001 | T002 | T001 | [成果](paper/one/report.md) |
""")
        works = {n["taskId"]: n for n in self.build()["nodes"] if n.get("taskId")}
        self.assertNotIn("T001", works)
        self.assertEqual(works["T002"]["reportIds"], ["report:agents/paper/one/report.md"])

    def test_work_definitions_use_identity_column_even_when_dependency_comes_first(self):
        self.write("agents/plan.md", """---
theme_id: agents
---
# 计划
## 对象与任务
| 前置任务 ID | 工作 ID | 类型／对象 | 本次目标 |
| --- | --- | --- | --- |
| 无 | T001 | paper／甲 | 阅读甲 |
| T001 | T002 | paper／乙 | 阅读乙 |
""")
        self.report()
        with (self.root / "agents/plan.md").open("a", encoding="utf-8") as plan:
            plan.write("\n## 成果索引\n\nT001、T002：[成果](paper/one/report.md)\n")
        graph = self.build()
        self.assertEqual({n["taskId"] for n in graph["nodes"] if n.get("taskId")}, {"T001", "T002"})
        self.assertEqual(graph["stats"]["objects"], 2)
        self.assertTrue(any(e["relation"] == "depends" and e["source"] == "work:agents:T001" and e["target"] == "work:agents:T002" for e in graph["edges"]))

    def test_dependency_ids_alone_do_not_create_work_definitions(self):
        self.write("agents/plan.md", "# 计划\n\n## 对象与任务\n| 前置工作 ID | 类型／对象 |\n| --- | --- |\n| T001 | paper／甲 |\n")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 0)
        self.assertTrue(any("工作定义行" in w for w in graph["warnings"]))

    def test_nested_work_and_dependency_tables_do_not_read_peer_sections(self):
        path = self.plan()
        content = path.read_text(encoding="utf-8").replace("## 对象与任务\n", "## 对象与任务\n\n### 论文\n")
        content = content.replace("| P1 | T001 |", "| P1 | 无 |")
        content += """
## 依赖与接受条件
### 本轮依赖
#### 论文核对
| 关系 | 下游 ← 前置 |
| --- | --- |
| D001 | T002 ← T001 |
## 其他记录
### 论文
| ID | 类型／对象 |
| --- | --- |
| T003 | paper／丙 |
### 本轮依赖
| 关系 | 下游 ← 前置 |
| --- | --- |
| D002 | T001 ← T002 |
"""
        path.write_text(content, encoding="utf-8")
        self.report()
        with (self.root / "agents/plan.md").open("a", encoding="utf-8") as plan:
            plan.write("\n## 成果索引\n\nT001、T002：[成果](paper/one/report.md)\n")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        dependencies = [(e["source"], e["target"]) for e in graph["edges"] if e["relation"] == "depends"]
        self.assertEqual(dependencies, [("work:agents:T001", "work:agents:T002")])

    def test_supplemental_report_is_pending_without_creating_or_delivering_work(self):
        self.report()
        self.plan("T001：[主报告](paper/one/report.md)")
        before_ids = {n["id"] for n in self.build()["nodes"] if n["kind"] == "object"}
        self.report("agents/paper/one/details.md")
        graph = self.build()
        self.assertEqual({n["id"] for n in graph["nodes"] if n["kind"] == "object"}, before_ids)
        self.assertEqual(graph["stats"]["reports"], 2)
        work = next(n for n in graph["nodes"] if n.get("taskId") == "T001")
        pending_id = "report:agents/paper/one/details.md"
        self.assertEqual(work["reportIds"], ["report:agents/paper/one/report.md"])
        self.assertEqual(work["pendingReportIds"], [pending_id])
        pending = next(r for r in graph["reports"] if r["id"] == pending_id)
        self.assertEqual(pending["associationStatus"], "pending")
        self.assertEqual(pending["workIds"], [])
        self.assertEqual(pending["candidateWorkIds"], [work["id"]])
        self.assertTrue(any("补充报告待关联" in w for w in graph["warnings"]))
        update_readme(self.root, graph, "https://example.com/")
        self.assertIn("[报告一](agents/paper/one/details.md) | — |", (self.root / "README.md").read_text(encoding="utf-8"))

    def test_shared_report_directory_keeps_ambiguous_supplement_pending(self):
        self.report()
        self.report("agents/paper/one/details.md")
        self.plan("T001、T002：[共同报告](paper/one/report.md)")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        pending = next(r for r in graph["reports"] if r["path"].endswith("details.md"))
        self.assertEqual(pending["candidateWorkIds"], ["work:agents:T001", "work:agents:T002"])
        self.assertTrue(all(n["reportIds"] == ["report:agents/paper/one/report.md"] and n["pendingReportIds"] == [pending["id"]]
                            for n in graph["nodes"] if n["kind"] == "object"))

    def test_explicit_supplement_binding_clears_pending_state_without_new_work(self):
        self.report()
        self.report("agents/paper/one/details.md")
        path = self.plan("T001：[主报告](paper/one/report.md)")
        self.assertTrue(self.build()["warnings"])
        path.write_text(path.read_text(encoding="utf-8") + "\nT002：[补充报告](paper/one/details.md)\n", encoding="utf-8")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        self.assertEqual(graph["warnings"], [])
        self.assertTrue(all(r["associationStatus"] == "explicit" for r in graph["reports"]))
        self.assertTrue(all(not n["pendingReportIds"] for n in graph["nodes"] if n["kind"] == "object"))

    def test_standalone_directory_keeps_one_stable_work_and_canonical_title(self):
        self.report()
        before = next(n for n in self.build()["nodes"] if n["kind"] == "object")
        supplement = self.report("agents/paper/one/aaa-details.md", run="supplement-run",
                                 items=[{"id": "supplement"}])
        supplement.write_text(supplement.read_text(encoding="utf-8").replace("# 报告一", "# 补充分析"), encoding="utf-8")
        graph = self.build()
        after = next(n for n in graph["nodes"] if n["kind"] == "object")
        self.assertEqual(graph["stats"]["objects"], 1)
        self.assertEqual(after["id"], before["id"])
        self.assertEqual(after["label"], "报告一")
        self.assertEqual(after["displayLabel"], "one")
        self.assertTrue(after["path"].endswith("/report.md"))
        self.assertEqual(after["runId"], before["runId"])
        self.assertEqual(len(after["reportIds"]), 2)
        self.assertEqual(graph["warnings"], [])

    def test_independent_delivery_directory_still_creates_a_work(self):
        self.report()
        self.plan("T001：[主报告](paper/one/report.md)")
        self.report("agents/paper/another/report.md")
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 2)
        standalone = [n for n in graph["nodes"] if n.get("sourceKind") == "report"]
        self.assertEqual(len(standalone), 1)
        self.assertEqual(standalone[0]["path"], "agents/paper/another/report.md")

    def test_old_type_first_report_and_plan_remain_readable_without_moving(self):
        self.report("paper/legacy/one/report.md")
        self.write("plans/legacy/plan.md", """---
theme_id: legacy
title: 既有主题
status: active
---
# 既有计划
## 对象与任务
| ID | 类型／对象 | 本次目标 |
| --- | --- | --- |
| T001 | paper／甲 | 核查甲 |
## 成果索引
T001：[既有报告](../../paper/legacy/one/report.md)
""")
        before = self.published_files()
        graph = self.build()
        self.assertEqual(graph["stats"]["objects"], 1)
        self.assertEqual(graph["themeOverview"][0]["planPath"], "plans/legacy/plan.md")
        work = next(n for n in graph["nodes"] if n.get("taskId"))
        self.assertEqual(work["reportIds"], ["report:paper/legacy/one/report.md"])
        self.assertEqual(self.published_files(), before)

    def test_theme_first_chinese_official_product_name_is_indexed(self):
        self.report("coding-agent/product/扣子/report.md")
        graph = self.build()
        work = next(n for n in graph["nodes"] if n["kind"] == "object")
        self.assertEqual((work["theme"], work["type"]), ("coding-agent", "product"))
        self.assertEqual(work["path"], "coding-agent/product/扣子/report.md")

    def test_support_directories_do_not_become_theme_roots(self):
        self.report("docs/paper/example/report.md")
        self.write("docs/plan.md", "---\ntheme_id: docs\n---\n# 文档计划\n")
        self.assertEqual(self.build()["nodes"], [])


if __name__ == "__main__":
    unittest.main()
