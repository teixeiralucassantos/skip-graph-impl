import random

import pytest

from skip_graph_impl import SkipGraph


class TestSkipGraph:
    def test_insert_and_search(self):
        graph = SkipGraph(max_level=8)
        items = [(10, 100), (20, 200), (5, 50), (15, 150), (25, 250), (1, 10), (30, 300)]
        for key, value in items:
            graph.insert(key, value)
        for key, value in items:
            assert graph.search(key) == value

    def test_searching_a_missing_key_returns_none(self):
        graph = SkipGraph(max_level=8)
        graph.insert(1, 10)
        assert graph.search(999) is None

    def test_updating_an_existing_key_overwrites_its_value(self):
        graph = SkipGraph(max_level=8)
        graph.insert(10, 100)
        graph.insert(10, 999)
        assert graph.search(10) == 999

    def test_to_sorted_list_matches_pythons_own_sorted(self):
        graph = SkipGraph(max_level=8)
        items = [(10, 100), (20, 200), (5, 50), (15, 150), (25, 250)]
        for key, value in items:
            graph.insert(key, value)
        assert graph.to_sorted_list() == sorted(items)

    def test_len_tracks_the_number_of_distinct_keys(self):
        graph = SkipGraph(max_level=8)
        graph.insert(1, 10)
        graph.insert(2, 20)
        graph.insert(1, 999)
        assert len(graph) == 2

    def test_search_on_an_empty_graph_returns_none(self):
        assert SkipGraph(max_level=8).search(1) is None

    def test_rejects_a_non_positive_max_level(self):
        with pytest.raises(ValueError):
            SkipGraph(max_level=0)


class TestRandomStressAgainstDictAndSorted:
    def test_many_random_insertions_match_dict_and_sorted_behavior(self):
        """The core correctness property: search results and
        sorted traversal must match an independent Python dict
        and sorted(), across many random insertion sequences and
        random membership-vector assignments, plus checks that
        never-inserted keys are never falsely reported present."""
        rng = random.Random(1)
        for _ in range(50):
            graph = SkipGraph(max_level=6)
            reference = {}
            for _ in range(100):
                key = rng.randint(0, 500)
                value = rng.randint(0, 10000)
                graph.insert(key, value)
                reference[key] = value

            for key, value in reference.items():
                assert graph.search(key) == value

            assert graph.to_sorted_list() == sorted(reference.items())

            for _ in range(20):
                probe = rng.randint(1000, 2000)
                if probe not in reference:
                    assert graph.search(probe) is None
