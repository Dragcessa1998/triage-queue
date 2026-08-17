# Triage Queue

Standard-library Python implementation of a hospital triage priority queue. Level 1 is served before level 2, then level 3; patients within a level are served FIFO.

```bash
python3 -m unittest -v
python3 triage_queue.py
```

See `DESIGN.md` for the data-structure and concurrency decisions.
