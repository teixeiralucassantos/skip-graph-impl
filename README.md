# skip-graph-impl

A simplified, single-process skip graph - built entirely from
scratch - with membership-vector levels and search descending
from the highest level down to 0.

## Decisions worth knowing

- **A real skip graph is a distributed structure** where each
  node lives on its own machine and only knows its direct
  neighbors at each level. This project keeps every node's key
  and random membership vector in one sorted-by-key list and
  derives each level's group on demand, which captures the core
  level structure and search algorithm without implementing any
  networking - a deliberate scope reduction, not an oversight.
- **At level `i`, nodes are grouped by sharing the first `i` bits
  of their membership vector**; level 0's group is always every
  node (an empty prefix always "matches"), which is what
  guarantees `search` is always correct in the end: even if the
  higher-level descent does not narrow things down perfectly, the
  final level-0 pass is an exact binary search over the complete,
  sorted set of nodes.
- **Each node's membership vector is assigned once, randomly, at
  first insertion** and never changes - which bits two nodes
  happen to share is what determines how far up the levels they
  stay grouped together, with no two nodes guaranteed to share
  any bits beyond what random chance gives them.

## Usage

```python
from skip_graph_impl import SkipGraph

graph = SkipGraph(max_level=10)
for peer_id in [101, 205, 310, 150]:
    graph.insert(peer_id, f"peer-{peer_id}")

graph.search(205)          # "peer-205"
graph.to_sorted_list()     # every (key, value) pair in ascending key order
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: a peer-lookup
scenario, empty-graph and invalid-`max_level` edge cases, and 50
random trials (100 insertions each) matched against an
independent Python `dict` (for search) and `sorted()` (for
traversal), including checks that never-inserted keys are never
falsely reported as present.

- `test_many_random_insertions_match_dict_and_sorted_behavior` is
  the strongest available correctness check - confirming search
  results and sorted traversal always agree with the simpler
  Python built-ins, across many random insertion sequences and
  random membership-vector assignments.

## Known limitations

- This is a single-process simplification, not a true distributed
  skip graph - no networking, no node failure handling, and no
  per-node neighbor pointers are maintained; each query
  recomputes its level groups by scanning the full node list,
  which is O(n) per level rather than the O(1)-per-hop a real
  distributed skip graph achieves with maintained neighbor
  pointers.
- No deletion support.
