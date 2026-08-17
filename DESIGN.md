# Design

`TriageQueue` stores one `collections.deque` per severity. Enqueue is O(1), and finding the next patient checks only three fixed queues, so it is effectively O(1). A single deque cannot prioritize a newly arrived critical patient; a sorted list would make insertion O(n), while a heap would need an additional sequence counter to preserve FIFO ties.

All reads and mutations use one lock. `dequeue` chooses and removes (`popleft`) the patient while holding that lock. Therefore, if a worker dequeues while another worker enqueues a critical patient, the operations have a single order: the chosen patient is removed exactly once, then the new patient becomes visible, or the critical patient is enqueued first and is selected. A patient cannot be handed to two workers.
