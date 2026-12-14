import contextlib
import io
import unittest

from dynamic_simulator import (
    DynamicEdgeServer,
    Task,
    estimate_edge_execution,
    estimate_queue_delay,
    run_dynamic_simulation,
)


class DynamicSimulationTests(unittest.TestCase):
    def run_quiet(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return run_dynamic_simulation(*args)

    def test_returned_collections_partition_tasks(self):
        result = self.run_quiet(1, 1, 3)
        self.assertEqual(len(result["tasks"]), 3)
        self.assertEqual(len(result["completed_tasks"]) + len(result["rejected_tasks"]), 3)
        self.assertEqual({id(t) for t in result["tasks"]},
                         {id(t) for t in result["completed_tasks"] + result["rejected_tasks"]})

    def test_completed_tasks_have_consistent_times_and_metrics(self):
        result = self.run_quiet(2, 2, 4)
        for task in result["completed_tasks"]:
            self.assertIn(task.decision, {"LOCAL", *(s.server_id for s in result["servers"])})
            self.assertGreaterEqual(task.completion_time, task.start_time)
            self.assertGreaterEqual(task.actual_latency, 0)
            self.assertGreaterEqual(task.actual_energy, 0)

    def test_rejected_tasks_are_explicit(self):
        result = self.run_quiet(1, 1, 3)
        for task in result["rejected_tasks"]:
            self.assertEqual(task.decision, "REJECTED")
            self.assertIsNone(task.completion_time)

    def test_queue_delay_and_execution_helpers(self):
        server = DynamicEdgeServer("edge-x", 4.0, cpu_slots=2)
        task = Task("T", "D", 0.0, 2.0, 8.0, 10.0)
        self.assertEqual(estimate_queue_delay(server, 1.5), 0.0)
        self.assertEqual(estimate_edge_execution(task, server), 2.0)

    def test_seeded_calls_are_reproducible(self):
        a, b = self.run_quiet(1, 1, 3), self.run_quiet(1, 1, 3)
        signature = lambda r: [(t.task_id, t.device_id, t.arrival_time, t.decision,
                                t.start_time, t.completion_time, t.actual_latency, t.actual_energy)
                               for t in r["tasks"]]
        self.assertEqual(signature(a), signature(b))


if __name__ == "__main__":
    unittest.main()
