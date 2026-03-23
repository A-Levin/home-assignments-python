# Home Assignments — Python

Python adaptations of real take-home assignments from tech companies.
Original Go solutions: [itkrasavchik/home-assignments](https://github.com/itkrasavchik/home-assignments)

## Assignments

| Company | Task | Stack |
|---------|------|-------|
| [Deliveroo](./deliveroo/) | Cron Expression Parser | Python, CLI, pytest |
| [Optiopay](./optiopay/) | Corporate Directory (LCA) | Python, algorithms, pytest |
| [Volume Finance](./volume-finance/) | Flight Path Tracker API | FastAPI, pytest |
| [Toptal](./toptal/) | Book Shop API | FastAPI, in-memory, auth |
| [Kima Finance](./kima-finance/) | Currency Conversion Service | FastAPI, background tasks |

## Requirements

```bash
pip install fastapi uvicorn pytest httpx
```

## Run tests

```bash
# All tests
pytest */test_*.py -v

# Single assignment
cd deliveroo && pytest test_main.py -v
```

## Notes

- All solutions are in Python 3.11+
- FastAPI used for REST services (analogous to Go's net/http + gin)
- In-memory storage used for simplicity (no DB dependencies to run)
- Each directory has its own README with task description and run instructions
