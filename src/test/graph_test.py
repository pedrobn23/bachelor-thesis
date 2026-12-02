"""
Module that implements automatic test cases for
Graph class.
"""

import logging
import os
from unittest import TestCase, main
from SATreduce import graph


class GraphTestCase(TestCase):
    """
    Test Class for Graph class.
    """

    def setUp(self):
        grf = {
            "a": {"d"},
            "b": {"c"},
            "c": {"b", "c", "d", "e"},
            "d": {"a", "c"},
            "e": {"c"},
            "f": set()
        }

        grf2 = {"a": {"b", "c"}, "b": {"c", "a"}, "c": {"b", "a"}}

        self.graph = graph.Graph(grf)
        self.graph2 = graph.Graph(grf2)

    def test_vertices(self):
        self.assertEqual(['a', 'b', 'c', 'd', 'e', 'f'], self.graph.vertices())

    def test_graph(self):
        self.assertEqual(
            {('a', 'd'), ('b', 'c'), ('c', 'b'), ('c', 'c'), ('c', 'd'),
             ('c', 'e'), ('d', 'a'), ('d', 'c'), ('e', 'c')},
            self.graph.edges())

    def test_add_vertex(self):
        self.graph.add_vertex('z')
        self.assertTrue('z' in self.graph.vertices())

    def test_add_edge(self):
        self.graph.add_edge('x', 'y')
        self.assertTrue(('x', 'y') in self.graph.edges())
        self.assertTrue(('y', 'x') in self.graph.edges())

    @staticmethod
    def check_correctness(g, path, check_cycle=False):
        if not path:
            return False
        length = len(g)
        if len(path) != length or set(path) != set(g.vertices()):
            return False
        for i in range(length - 1):
            if path[i + 1] not in g[path[i]]:
                return False
        if check_cycle and length > 1 and path[0] not in g[path[-1]]:
            return False
        return True

    def test_hamilton(self):
        self.assertEqual(
            self.graph.find_hamiltonian_path(check_cycle=True),
            [])

        path2 = self.graph2.find_hamiltonian_path(check_cycle=True)
        self.assertTrue(
            GraphTestCase.check_correctness(self.graph2, path2, check_cycle=True))

    def test_hamilton_cycle_c4(self):
        # Non-complete Hamiltonian graph (C4) with non-edges (a,c) and (b,d)
        c4 = graph.Graph({
            "a": {"b", "d"},
            "b": {"a", "c"},
            "c": {"b", "d"},
            "d": {"c", "a"},
        })
        cycle = c4.find_hamiltonian_path(check_cycle=True)
        self.assertTrue(
            GraphTestCase.check_correctness(c4, cycle, check_cycle=True))
        path = c4.find_hamiltonian_path(check_cycle=False)
        self.assertTrue(
            GraphTestCase.check_correctness(c4, path, check_cycle=False))

    def test_hamilton_small_edge_cases(self):
        single = graph.Graph({"a": set()})
        self.assertEqual(single.find_hamiltonian_path(check_cycle=False), ["a"])
        self.assertEqual(single.find_hamiltonian_path(check_cycle=True), [])

        pair = graph.Graph({"a": {"b"}, "b": {"a"}})
        self.assertTrue(
            GraphTestCase.check_correctness(
                pair, pair.find_hamiltonian_path(check_cycle=False)))
        self.assertEqual(pair.find_hamiltonian_path(check_cycle=True), [])

    def test_coloring(self):
        self.assertFalse(self.graph2.coloring(2))
        self.assertEqual(self.graph2.minimum_coloring(), 3)
        self.assertIsNone(self.graph.minimum_coloring())  # has self-loop on 'c'
        self.assertTrue(graph.Graph().coloring(0))
        self.assertEqual(graph.Graph().minimum_coloring(), 0)
        with self.assertRaises(ValueError):
            self.graph2.coloring(-1)

    def test_domin(self):
        self.assertTrue(self.graph2.dominating_subset(1))
        self.assertEqual(self.graph2.minimum_dominating_subset(), 1)

        # Edgeless graph on 3 vertices: dominating set requires all 3 vertices
        edgeless = graph.Graph({"a": set(), "b": set(), "c": set()})
        self.assertFalse(edgeless.dominating_subset(2))
        self.assertTrue(edgeless.dominating_subset(3))
        self.assertEqual(edgeless.minimum_dominating_subset(), 3)

        # Verify logging.info formatting does not raise TypeError
        prev_level = logging.getLogger().level
        logging.getLogger().setLevel(logging.INFO)
        try:
            self.assertTrue(self.graph2.dominating_subset(1))
        finally:
            logging.getLogger().setLevel(prev_level)

    def test_random_graph(self):
        rg = graph.Graph.random_graph(5, 6)
        self.assertIsInstance(rg, graph.Graph)
        self.assertEqual(len(rg.vertices()), 5)
        for v in rg:
            self.assertNotIn(v, rg[v])

    def test_add_from_text(self):
        sample = os.path.join(
            os.path.dirname(__file__), 'graphs', 'structured-type1-100nodes.txt')
        g = graph.Graph()
        g.add_from_text(sample)
        self.assertEqual(len(g.vertices()), 100)
        self.assertGreater(len(g.edges()), 0)


if __name__ == '__main__':
    main()
