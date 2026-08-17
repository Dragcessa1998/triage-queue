import unittest
from datetime import datetime, timedelta, timezone

from triage_queue import EmptyTriageQueueError, Patient, TriageQueue, run_cli


class TriageQueueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.queue = TriageQueue()
        self.now = datetime.now(timezone.utc)

    def test_priority_then_fifo(self) -> None:
        patients = [
            Patient("Standard", 3, self.now),
            Patient("Urgent first", 2, self.now + timedelta(seconds=1)),
            Patient("Critical", 1, self.now + timedelta(seconds=2)),
            Patient("Urgent second", 2, self.now + timedelta(seconds=3)),
        ]
        for patient in patients:
            self.queue.enqueue(patient)
        self.assertEqual(
            [patient.name for patient in self.queue.list_queue()],
            ["Critical", "Urgent first", "Urgent second", "Standard"],
        )
        self.assertEqual(self.queue.peek().name, "Critical")
        self.assertEqual(self.queue.dequeue().name, "Critical")
        self.assertEqual(self.queue.dequeue().name, "Urgent first")

    def test_stats_include_every_level(self) -> None:
        self.queue.enqueue(Patient("A", 1))
        self.queue.enqueue(Patient("B", 3))
        self.assertEqual(self.queue.stats(), {1: 1, 2: 0, 3: 1})

    def test_empty_operations_are_meaningful(self) -> None:
        with self.assertRaisesRegex(EmptyTriageQueueError, "No patients"):
            self.queue.peek()
        with self.assertRaisesRegex(EmptyTriageQueueError, "No patients"):
            self.queue.dequeue()

    def test_patient_validation(self) -> None:
        with self.assertRaises(ValueError):
            Patient("", 1)
        with self.assertRaises(ValueError):
            Patient("A", 4)

    def test_cli_handles_invalid_input_and_empty_queue(self) -> None:
        answers = iter(["x", "2", "1", "Ada", "9", "0"])
        output: list[str] = []
        run_cli(lambda _: next(answers), output.append)
        self.assertTrue(any("Unknown option" in line for line in output))
        self.assertTrue(any("No patients" in line for line in output))
        self.assertTrue(any("number from 1 to 3" in line for line in output))


if __name__ == "__main__":
    unittest.main()
