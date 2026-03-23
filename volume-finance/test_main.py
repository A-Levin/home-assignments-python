import pytest
from main import find_flight_path


def test_single_flight():
    assert find_flight_path([["SFO", "EWR"]]) == ["SFO", "EWR"]


def test_two_flights():
    assert find_flight_path([["ATL", "EWR"], ["SFO", "ATL"]]) == ["SFO", "ATL", "EWR"]


def test_four_flights():
    result = find_flight_path([
        ["IND", "EWR"], ["SFO", "ATL"], ["GSO", "IND"], ["ATL", "GSO"]
    ])
    assert result == ["SFO", "ATL", "GSO", "IND", "EWR"]


def test_no_starting_airport_raises():
    with pytest.raises(ValueError):
        find_flight_path([["A", "B"], ["B", "A"]])
