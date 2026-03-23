import pytest
from main import Employee, _find_common_manager


@pytest.fixture
def org():
    alice = Employee("Alice")
    david = Employee("David")
    frank = Employee("Frank")
    bob = Employee("Bob", reports=[alice, david])
    eve = Employee("Eve", reports=[frank])
    claire = Employee("Claire", reports=[bob, eve])
    return claire


def test_common_manager_siblings(org):
    assert _find_common_manager(org, "Alice", "David") == "Bob"


def test_common_manager_across_branches(org):
    assert _find_common_manager(org, "Alice", "Frank") == "Claire"


def test_manager_and_direct_report(org):
    assert _find_common_manager(org, "Bob", "Alice") == "Bob"


def test_ceo_is_common_manager(org):
    assert _find_common_manager(org, "Bob", "Frank") == "Claire"
