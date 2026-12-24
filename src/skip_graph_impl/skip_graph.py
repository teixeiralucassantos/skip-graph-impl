"""A simplified, single-process skip graph - built from scratch.

A real skip graph is a distributed structure where each node
lives on its own machine and only knows its direct neighbors at
each level. This simplified version keeps every node's key and
random membership vector in one sorted-by-key list and derives
each level's neighbor relationships on demand, so it captures the
core search algorithm and level structure without the networking
machinery - a deliberate scope reduction documented below.

At level `i`, two nodes are linked together only if their
membership vectors agree on their first `i` bits; within that
shared-prefix group, nodes are still ordered by key. Level 0 has
every node in one group (an empty shared prefix always matches),
giving an ordinary sorted list; each increasing level splits nodes
into exponentially smaller groups, which is what gives search its
expected O(log n) behavior overall, this implementation's
per-level group recomputation aside.
"""

from __future__ import annotations

import bisect
import random

__all__ = ["SkipGraph"]


class _Node:
    __slots__ = ("key", "value", "membership_vector")

    def __init__(self, key: int, value: int, membership_vector: str) -> None:
        self.key = key
        self.value = value
        self.membership_vector = membership_vector


class SkipGraph:
    """A skip graph mapping integer keys to values, supporting
    O(log n)-in-expectation search by descending through levels
    from the highest down to 0.

    Each node's `membership_vector` is `max_level` random bits,
    assigned once at insertion and never changed - every node
    trivially belongs to the level-0 group (empty prefix), and a
    node's presence at level `i > 0` depends only on how many
    leading bits it happens to share with whichever node search
    is currently examining, not on any separately maintained
    per-level list.
    """

    def __init__(self, max_level: int = 16) -> None:
        if max_level < 1:
            raise ValueError("max_level must be at least 1")
        self._max_level = max_level
        self._nodes: list[_Node] = []
        self._rng = random.Random(0)

    def __len__(self) -> int:
        return len(self._nodes)

    def _find_position(self, key: int) -> int:
        return bisect.bisect_left([node.key for node in self._nodes], key)

    def insert(self, key: int, value: int) -> None:
        """Inserts `key` with `value` (updating it if already
        present), assigning a fresh random membership vector only
        on first insertion."""
        position = self._find_position(key)
        if position < len(self._nodes) and self._nodes[position].key == key:
            self._nodes[position].value = value
            return

        membership_vector = "".join(
            self._rng.choice("01") for _ in range(self._max_level)
        )
        self._nodes.insert(position, _Node(key, value, membership_vector))

    def _group_at_level(self, prefix: str, level: int) -> list[_Node]:
        return [
            node
            for node in self._nodes
            if node.membership_vector[:level] == prefix[:level]
        ]

    def search(self, key: int) -> int | None:
        """Returns the value stored for `key`, or `None` if not
        present, by descending levels from `max_level` down to 0:
        at each level, narrow to the group of nodes sharing the
        current node's membership-vector prefix for that level,
        binary-search that group for the closest node to `key`,
        and move down a level from there - level 0's group is
        every node, giving an exact answer at the bottom."""
        if not self._nodes:
            return None

        current = self._nodes[0]

        for level in range(self._max_level, -1, -1):
            group = self._group_at_level(current.membership_vector, level)
            group_keys = [node.key for node in group]
            position = bisect.bisect_left(group_keys, key)

            if position < len(group) and group[position].key == key:
                return group[position].value

            if position > 0:
                current = group[position - 1]
            elif group:
                current = group[0]

        return None

    def to_sorted_list(self) -> list[tuple[int, int]]:
        """Returns every `(key, value)` pair in ascending key
        order."""
        return [(node.key, node.value) for node in self._nodes]
