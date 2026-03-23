from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Employee:
    name: str
    reports: list[Employee] = field(default_factory=list)


class CorporateDirectory:
    def __init__(self, ceo: Employee):
        self.ceo = ceo

    def find_common_manager(self, a: str, b: str) -> str | None:
        result = self._search(self.ceo, a, b)
        return result.name if result else None

    def _search(self, node: Employee, a: str, b: str) -> Employee | None:
        count = (1 if node.name == a else 0) + (1 if node.name == b else 0)
        found_in_subtrees: Employee | None = None

        for report in node.reports:
            subtree_result = self._search(report, a, b)
            if subtree_result:
                if found_in_subtrees:
                    return node
                found_in_subtrees = subtree_result
                if hasattr(subtree_result, "_count"):
                    count += subtree_result._count
                    del subtree_result._count

        if found_in_subtrees and count == 0:
            return found_in_subtrees

        if count + self._count_in_result(found_in_subtrees) >= 2:
            return node

        if count > 0 or found_in_subtrees:
            node._count = count
            return node

        return None

    def _count_in_result(self, node: Employee | None) -> int:
        if node is None:
            return 0
        c = getattr(node, "_count", 0)
        if hasattr(node, "_count"):
            del node._count
        return c


def _find_common_manager(root: Employee, a: str, b: str) -> str | None:
    def dfs(node: Employee) -> tuple[int, Employee | None]:
        count = (1 if node.name == a else 0) + (1 if node.name == b else 0)
        for report in node.reports:
            sub_count, result = dfs(report)
            if result:
                return 0, result
            count += sub_count
        if count == 2:
            return 0, node
        return count, None

    _, result = dfs(root)
    return result.name if result else None


if __name__ == "__main__":
    # Example org: Claire -> Bob -> Alice, David
    #                      -> Eve -> David
    alice = Employee("Alice")
    david = Employee("David")
    bob = Employee("Bob", reports=[alice, david])
    eve = Employee("Eve", reports=[Employee("Frank")])
    claire = Employee("Claire", reports=[bob, eve])

    print(_find_common_manager(claire, "Alice", "David"))  # Bob
    print(_find_common_manager(claire, "Alice", "Frank"))  # Claire
    print(_find_common_manager(claire, "Bob", "Frank"))    # Claire
