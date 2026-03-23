# Cron Expression Parser

**Original task:** Deliveroo take-home assignment.

Parse a cron string and expand each field to show the times at which it will run.

Handles: `*`, `*/step`, `start-end`, `start-end/step`, `a,b,c` and combinations.

## Usage

```bash
python main.py "*/15 0 1,15 * 1-5 /usr/bin/find"
```

Output:
```
minute        0 15 30 45
hour          0
day of month  1 15
month         1 2 3 4 5 6 7 8 9 10 11 12
day of week   1 2 3 4 5
command       /usr/bin/find
```

## Tests

```bash
pytest test_main.py -v
```
