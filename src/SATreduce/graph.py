"""
A simple Python Module, demonstrating the essential
facts and functionalities of graphs.

Implements functions find_hamiltonian_path, coloring,
minimum_coloring, dominating_subset, and minimum_dominating_subset
that reduce these problems to SAT.

We use internally the CaDiCaL solver.
Improved from: https://www.python-course.eu/graphs_python.php
"""

import re
import random
import logging
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from SATreduce.utility import xvar


class Graph(dict):
    """
    Class that implements an undirected graph. Inherited from
    dict data structure.
    """

    def __init__(self, graph_dict=None):
        """ Initializes a graph object.
            If no dictionary or None is given,
            an empty dictionary will be used.
            Might raise ValueError exception.
        """
        if graph_dict is None:
            graph_dict = {}

        for k in graph_dict:
            if not isinstance(k, str):
                raise ValueError('Nodes should be identified with str')
            if not isinstance(graph_dict[k], set):
                raise ValueError('Destinies should be a set')

            for vertex in graph_dict[k]:
                if vertex not in graph_dict:
                    raise ValueError('Destinies should be a node.')

        # Copy adjacency sets and ensure undirected symmetry
        copied = {k: set(v) for k, v in graph_dict.items()}
        for k, neighbours in list(copied.items()):
            for vertex in list(neighbours):
                copied[vertex].add(k)

        super().__init__(copied)

    def vertices(self):
        """ Returns the vertices of a graph """
        return list(self.keys())

    def edges(self):
        """ Returns the edges of a graph """
        return set(
            (origin, destiny) for origin, destiny in self.iterate_edges())

    def add_vertex(self, vertex):
        """
        If the vertex "vertex" is not in the graph,
        a key "vertex" with an empty set as a value
        is added to the dictionary.
        Otherwise nothing has to be done.

        Might raise ValueError exception.
        """
        if not isinstance(vertex, str):
            raise ValueError('Nodes should be identified with str')

        if vertex not in self:
            self[vertex] = set()

    def add_edge(self, ori, des):
        """
        Add a new undirected edge to the graph.
        Requires that nodes are of type str.

        Might raise ValueError exception.
        """
        if not isinstance(ori, str) or not isinstance(des, str):
            raise ValueError('Nodes should be identified with str')

        for vertex in (ori, des):
            if vertex not in self:
                self[vertex] = set()

        self[ori].add(des)
        self[des].add(ori)

    def add_from_text(self, filename):
        """
        A method that reads a graph from text.

        Format done as in http://wwwinfo.deis.unical.it/npdatalog/-
        experiments/hamiltoniancycle.htm

        Requires as param a file path.
        """
        node_re = re.compile(r'^node\(([^)]+)\)\.$')
        edge_re = re.compile(r'^edge\(([^,]+),([^)]+)\)\.$')

        with open(filename) as file_:
            for raw_line in file_:
                line = raw_line.strip()
                if not line or line.startswith('start('):
                    continue
                node_match = node_re.match(line)
                if node_match:
                    self.add_vertex(node_match.group(1).strip())
                    continue
                edge_match = edge_re.match(line)
                if edge_match:
                    self.add_edge(edge_match.group(1).strip(),
                                  edge_match.group(2).strip())

    def iterate_edges(self):
        """ Generates the directed pairs (u, v) representing edges of the graph. """
        for key, values in self.items():
            for vertex in values:
                yield (key, vertex)

    def __str__(self):
        res = "vertices: "
        res += " ".join(self)
        res += "\nedges: "

        for index, edge in enumerate(self.iterate_edges(), start=1):
            res += str(edge) + " "
            if index % 4 == 0:
                res += "\n       "

        return res

    def find_hamiltonian_path(self, check_cycle=False):
        """
        Should it exist, find a Hamiltonian path (or cycle if
        check_cycle=True) on current graph. Otherwise return empty list.
        """
        vertices = self.vertices()
        length = len(vertices)

        if length == 0:
            return []
        if length == 1:
            return [] if check_cycle else list(vertices)
        if length == 2 and check_cycle:
            return []
        if not self.edges():
            return []

        logging.info('Codifying SAT Solver...')
        vpool = IDPool()
        names = {integer + 1: vertex for integer, vertex in enumerate(vertices)}

        for position_in_path in range(length):
            for vertex in range(1, length + 1):
                vpool.id(xvar(vertex, position_in_path))

        with Solver(name='cd') as solver:
            logging.info(' -> Codifying: All Positions occupied')
            for position_in_path in range(length):
                var_list = [
                    vpool.id(xvar(vertex, position_in_path))
                    for vertex in range(1, length + 1)
                ]
                cnf = CardEnc.equals(lits=var_list, vpool=vpool)
                solver.append_formula(cnf)

            logging.info(' -> Codifying: All vertex visited')
            for vertex in range(1, length + 1):
                var_list = [
                    vpool.id(xvar(vertex, position_in_path))
                    for position_in_path in range(length)
                ]
                cnf = CardEnc.equals(lits=var_list, vpool=vpool)
                solver.append_formula(cnf)

            logging.info(' -> Codifying: Adjacency Matrix')
            edges = self.edges()
            for vertex_a in range(1, length + 1):
                for vertex_b in range(vertex_a + 1, length + 1):
                    if (names[vertex_a], names[vertex_b]) not in edges:
                        for position_in_path in range(length - 1):
                            solver.add_clause([
                                -vpool.id(xvar(vertex_a, position_in_path)),
                                -vpool.id(xvar(vertex_b, position_in_path + 1)),
                            ])
                            solver.add_clause([
                                -vpool.id(xvar(vertex_b, position_in_path)),
                                -vpool.id(xvar(vertex_a, position_in_path + 1)),
                            ])

                        if check_cycle:
                            solver.add_clause([
                                -vpool.id(xvar(vertex_b, length - 1)),
                                -vpool.id(xvar(vertex_a, 0))
                            ])
                            solver.add_clause([
                                -vpool.id(xvar(vertex_b, 0)),
                                -vpool.id(xvar(vertex_a, length - 1))
                            ])

            logging.info('Running SAT Solver...')
            solution = []
            if solver.solve():
                model_set = set(solver.get_model())
                for position_in_path in range(length):
                    for vertex in range(1, length + 1):
                        if vpool.id(xvar(vertex, position_in_path)) in model_set:
                            solution.append(names[vertex])
                            break

        return solution

    def coloring(self, n_color):
        """
        Returns whether or not there exists a proper vertex coloring
        of, at most, n_color colors.

        Accepts one param:
        - n_color: number of colors to check

        Might raise ValueError exception.
        """
        if n_color < 0:
            raise ValueError('Number of colors must be a non-negative integer')

        if n_color == 0:
            return not bool(self.vertices())

        if not self.vertices():
            return True

        logging.info('\nCodifying SAT Solver...')
        vpool = IDPool()

        with Solver(name='cd') as solver:
            logging.info(' -> Codifying: Every vertex must have a color, and only one')
            for vertex in self.vertices():
                cnf = CardEnc.equals(lits=[
                    vpool.id('{}color{}'.format(vertex, color))
                    for color in range(n_color)
                ],
                                     vpool=vpool,
                                     encoding=0)
                solver.append_formula(cnf)

            logging.info(' -> Codifying: No two neighbours can have the same color')
            for vertex in self.vertices():
                for neighbour in self[vertex]:
                    if vertex <= neighbour:
                        for color in range(n_color):
                            solver.add_clause([
                                -vpool.id('{}color{}'.format(vertex, color)),
                                -vpool.id('{}color{}'.format(neighbour, color))
                            ])

            logging.info('Running SAT Solver...')
            return solver.solve()

    def minimum_coloring(self):
        """
        Using binary search, return the size of the minimum proper coloring
        (chromatic number), or None if no proper coloring exists (e.g. self-loop).
        """
        if not self.vertices():
            return 0
        if any(vertex in self[vertex] for vertex in self):
            return None

        low, high = 1, len(self)
        while low < high:
            mid = (low + high) // 2
            if self.coloring(mid):
                high = mid
            else:
                low = mid + 1

        return low

    def dominating_subset(self, k=1):
        """
        Check if there exists a dominating subset of, at most, k vertices.

        Accepts as param:
        - k: maximum size of the dominating subset (non-negative integer).

        Might raise ValueError exception.
        """
        if k < 0:
            raise ValueError('k must be a non-negative integer')

        vertices = self.vertices()
        if not vertices:
            return True
        if k == 0:
            return False
        if k >= len(vertices):
            return True

        logging.info('\nCodifying SAT Solver...')
        vpool = IDPool()
        vertices_ids = [vpool.id(vertex) for vertex in vertices]

        with Solver(name='cd') as solver:
            logging.info(' -> Codifying: Every vertex must be accessible')
            for vertex in vertices:
                solver.add_clause(
                    [vpool.id(vertex)] +
                    [vpool.id(adjacent_vertex) for adjacent_vertex in self[vertex]
                     if adjacent_vertex != vertex])

            logging.info(' -> Codifying: At most %s vertices should be selected', k)
            cnf = CardEnc.atmost(lits=vertices_ids, bound=k, vpool=vpool)
            solver.append_formula(cnf)

            logging.info('Running SAT Solver...')
            return solver.solve()

    def minimum_dominating_subset(self):
        """
        Using binary search, return the size of the minimum dominating subset.
        """
        if not self.vertices():
            return 0

        low, high = 1, len(self)
        while low < high:
            mid = (low + high) // 2
            if self.dominating_subset(mid):
                high = mid
            else:
                low = mid + 1

        return low

    @classmethod
    def random_graph(cls, n_vertices, n_edges):
        """
        Class method that returns a random simple undirected graph.

        Receives two params:
        - n_vertices: the number of vertices
        - n_edges: the number of edges to attempt to add
        """
        if n_vertices < 0 or n_edges < 0:
            raise ValueError('n_vertices and n_edges must be non-negative')

        graph = cls()
        for i in range(n_vertices):
            graph.add_vertex(str(i))

        if n_vertices >= 2:
            for _ in range(n_edges):
                ori = random.randint(0, n_vertices - 1)
                des = random.randint(0, n_vertices - 1)
                while des == ori:
                    des = random.randint(0, n_vertices - 1)
                graph.add_edge(str(ori), str(des))

        return graph
