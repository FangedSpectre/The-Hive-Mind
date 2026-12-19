import unittest

from hive.agents import CriticAgent, Finding, PlannerAgent
from hive.blackboard import Blackboard
from hive.runtime import HiveRuntime


class PlannerTests(unittest.TestCase):
    def test_splits_on_then_and_semicolon(self):
        board = Blackboard()
        steps = PlannerAgent().plan("compute 1 + 1 then count the words in 'a b'; sort them", board)
        self.assertEqual(len(steps), 3)
        self.assertEqual(steps[0], "compute 1 + 1")

    def test_single_step_task(self):
        board = Blackboard()
        self.assertEqual(PlannerAgent().plan("compute 2 + 2", board), ["compute 2 + 2"])


class CriticTests(unittest.TestCase):
    def test_approves_good_finding(self):
        critique = CriticAgent().review(Finding(step="s", tool="calculate", value=4), Blackboard())
        self.assertTrue(critique.approved)
        self.assertEqual(critique.notes, ())

    def test_rejects_failed_finding(self):
        critique = CriticAgent().review(
            Finding(step="s", tool="calculate", error="boom", confidence=0.0), Blackboard()
        )
        self.assertFalse(critique.approved)
        self.assertIn("step failed: boom", critique.notes)

    def test_rejects_empty_result(self):
        critique = CriticAgent().review(Finding(step="s", tool="text_stats", value=[]), Blackboard())
        self.assertFalse(critique.approved)


class RuntimeTests(unittest.TestCase):
    def test_end_to_end_multi_step_run(self):
        runtime = HiveRuntime()
        result = runtime.run("compute 12 * (3 + 4) then count the words in 'one two three'")

        self.assertEqual(len(result.findings), 2)
        self.assertEqual(result.findings[0].value, 84)
        self.assertEqual(result.findings[1].value["words"], 3)
        self.assertIn("84", result.answer)
        self.assertTrue(all(critique["approved"] for critique in result.critiques))

    def test_blackboard_receives_plan_findings_and_answer(self):
        runtime = HiveRuntime()
        result = runtime.run("compute 2 + 2")

        self.assertIsNotNone(result.board.latest("plan"))
        self.assertIsNotNone(result.board.latest("answer"))
        self.assertTrue(result.board.by_tag("finding"))

    def test_unrouted_step_is_reported_not_crashed(self):
        result = HiveRuntime().run("book a flight to Oslo")
        self.assertFalse(result.findings[0].ok)
        self.assertIn("no tool matched", result.findings[0].error)
        self.assertIn("failed", result.answer)

    def test_trace_records_each_phase(self):
        result = HiveRuntime().run("compute 5 + 5")
        events = [record["event"] for record in result.trace]
        self.assertEqual(events[0], "run.start")
        self.assertIn("plan.ready", events)
        self.assertIn("step.dispatch", events)
        self.assertIn("step.review", events)
        self.assertEqual(events[-1], "run.finish")

    def test_event_callback_matches_trace(self):
        seen = []
        runtime = HiveRuntime(on_event=seen.append)
        result = runtime.run("compute 1 + 1")
        self.assertEqual(len(seen), len(result.trace))
        self.assertEqual(seen[-1]["event"], "run.finish")

    def test_empty_task_raises(self):
        with self.assertRaises(ValueError):
            HiveRuntime().run("   ")

    def test_to_dict_is_json_friendly(self):
        import json

        payload = HiveRuntime().run("compute 3 + 3").to_dict()
        self.assertEqual(payload["findings"][0]["value"], 6)
        json.dumps(payload)


if __name__ == "__main__":
    unittest.main()
