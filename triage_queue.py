"""Terminal triage queue with priority by severity and FIFO within a level."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import Lock
from typing import Callable


class EmptyTriageQueueError(LookupError):
    """Raised when no patient is waiting."""


@dataclass(frozen=True)
class Patient:
    name: str
    triage_level: int
    arrived_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        normalized_name = self.name.strip()
        if not normalized_name:
            raise ValueError("Patient name cannot be empty.")
        if self.triage_level not in (1, 2, 3):
            raise ValueError("Triage level must be 1, 2, or 3.")
        object.__setattr__(self, "name", normalized_name)


class TriageQueue:
    """Three FIFO queues selected in strict triage-priority order."""

    def __init__(self) -> None:
        self._queues: dict[int, deque[Patient]] = {1: deque(), 2: deque(), 3: deque()}
        self._lock = Lock()

    def enqueue(self, patient: Patient) -> None:
        if not isinstance(patient, Patient):
            raise TypeError("enqueue expects a Patient instance.")
        with self._lock:
            self._queues[patient.triage_level].append(patient)

    def dequeue(self) -> Patient:
        with self._lock:
            for level in (1, 2, 3):
                if self._queues[level]:
                    return self._queues[level].popleft()
        raise EmptyTriageQueueError("No patients are waiting.")

    def peek(self) -> Patient:
        with self._lock:
            for level in (1, 2, 3):
                if self._queues[level]:
                    return self._queues[level][0]
        raise EmptyTriageQueueError("No patients are waiting.")

    def list_queue(self) -> list[Patient]:
        with self._lock:
            return [patient for level in (1, 2, 3) for patient in self._queues[level]]

    def stats(self) -> dict[int, int]:
        with self._lock:
            return {level: len(queue) for level, queue in self._queues.items()}


def _read_level(input_fn: Callable[[str], str] = input) -> int:
    raw = input_fn("Triage level (1 critical, 2 urgent, 3 standard): ").strip()
    try:
        level = int(raw)
    except ValueError as exc:
        raise ValueError("Enter a number from 1 to 3.") from exc
    if level not in (1, 2, 3):
        raise ValueError("Enter a number from 1 to 3.")
    return level


def run_cli(input_fn: Callable[[str], str] = input, output_fn: Callable[[str], None] = print) -> None:
    queue = TriageQueue()
    actions = "\n1 Add patient | 2 Call next | 3 Peek | 4 List | 5 Stats | 0 Exit"
    while True:
        output_fn(actions)
        choice = input_fn("Choose: ").strip()
        try:
            if choice == "0":
                output_fn("Goodbye.")
                return
            if choice == "1":
                queue.enqueue(Patient(input_fn("Patient name: "), _read_level(input_fn)))
                output_fn("Patient added.")
            elif choice == "2":
                output_fn(f"Call: {queue.dequeue().name}")
            elif choice == "3":
                output_fn(f"Next: {queue.peek().name}")
            elif choice == "4":
                waiting = queue.list_queue()
                output_fn("\n".join(f"L{p.triage_level} — {p.name}" for p in waiting) or "Queue empty.")
            elif choice == "5":
                counts = queue.stats()
                output_fn(f"Critical: {counts[1]} | Urgent: {counts[2]} | Standard: {counts[3]}")
            else:
                output_fn("Unknown option.")
        except (EmptyTriageQueueError, TypeError, ValueError) as exc:
            output_fn(f"Error: {exc}")


if __name__ == "__main__":
    run_cli()
