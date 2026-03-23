import pytest
from main import parse_cron, parse_field


def test_example_from_task():
    result = parse_cron("*/15 0 1,15 * 1-5 /usr/bin/find")
    assert "0 15 30 45" in result
    assert "day of month  1 15" in result
    assert "day of week   1 2 3 4 5" in result
    assert "/usr/bin/find" in result


def test_star_expands_all():
    values = parse_field("*", 0, 59)
    assert values == list(range(60))


def test_step():
    assert parse_field("*/15", 0, 59) == [0, 15, 30, 45]


def test_range():
    assert parse_field("1-5", 0, 6) == [1, 2, 3, 4, 5]


def test_list():
    assert parse_field("1,15", 1, 31) == [1, 15]


def test_step_from_value():
    assert parse_field("0-30/10", 0, 59) == [0, 10, 20, 30]
