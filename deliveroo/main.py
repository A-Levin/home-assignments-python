import sys

FIELDS = [
    ("minute", 0, 59),
    ("hour", 0, 23),
    ("day of month", 1, 31),
    ("month", 1, 12),
    ("day of week", 0, 6),
]


def parse_field(expr: str, min_val: int, max_val: int) -> list[int]:
    result = set()
    for part in expr.split(","):
        if "/" in part:
            range_part, step = part.split("/", 1)
            step = int(step)
            if range_part == "*":
                start, end = min_val, max_val
            elif "-" in range_part:
                start, end = map(int, range_part.split("-"))
            else:
                start, end = int(range_part), max_val
            result.update(range(start, end + 1, step))
        elif "-" in part:
            start, end = map(int, part.split("-"))
            result.update(range(start, end + 1))
        elif part == "*":
            result.update(range(min_val, max_val + 1))
        else:
            result.add(int(part))
    return sorted(result)


def parse_cron(cron_str: str) -> str:
    parts = cron_str.split(None, 5)
    if len(parts) < 6:
        raise ValueError(f"Expected 6 fields, got {len(parts)}")

    lines = []
    for i, (name, min_val, max_val) in enumerate(FIELDS):
        values = parse_field(parts[i], min_val, max_val)
        lines.append(f"{name:<14}{' '.join(map(str, values))}")
    lines.append(f"{'command':<14}{parts[5]}")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py '<cron expression>'", file=sys.stderr)
        sys.exit(1)
    print(parse_cron(sys.argv[1]))
