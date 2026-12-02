"""
This module implements some proofs to check efficiency of hamilton method.
We compare the hamilton path that we have implemented with a simple
backtrack search provided by mikkelam.

Los grafos de ejemplo provienen de http://wwwinfo.deis.unical.it/npdatalog/
"""

import os
import time
from SATreduce.graph import Graph
import networkx as nx


def hamilton(G):
    """
    Código obtenido de https://gist.github.com/mikkelam/ab7966e7ab1c441f947b.
    Todo el crédito de esta función es de mikkelam.
    """
    n = G.number_of_nodes()
    if n == 0:
        return None
    if n == 1:
        return list(G.nodes())

    F = [(G, [start]) for start in G.nodes()]
    while F:
        graph, path = F.pop()
        confs = []
        for node in graph.neighbors(path[-1]):
            conf_p = path[:]
            conf_p.append(node)
            conf_g = nx.Graph(graph)
            conf_g.remove_node(path[-1])
            confs.append((conf_g, conf_p))
        for g, p in confs:
            if len(p) == n:
                return p
            else:
                F.append((g, p))
    return None


def experiment(graph, make_backtrack):
    """
    Función experimento de prueba. No comprueba
    la veracidad del resultado sino su velocidad.
    """

    print('Graph info:')
    print(' - vertices:', len(graph.vertices()))
    print(' - edges:', len(graph.edges()))
    print()

    start_time = time.time()
    print('SAT solving - ')
    graph.find_hamiltonian_path()
    print('Solving last: ', (time.time() - start_time), 'segs.')
    print('\n\n')

    if make_backtrack:
        print('Backtrack solving - ')
        nx_graph = nx.Graph()
        nx_graph.add_nodes_from(graph.vertices())
        nx_graph.add_edges_from(graph.edges())
        start_time = time.time()
        hamilton(nx_graph)
        print('Solving last: ', (time.time() - start_time), 'segs.')
        print('\n\n')


if __name__ == '__main__':
    answer = input(
        '''
        Do you want to run backtrack solver, in addition to the sat solver?
        (Warning: lot of time involved) : (Y/N)
        '''
    ).strip().upper() == 'Y'
    graphs_dir = os.path.join(os.path.dirname(__file__), 'graphs')
    graph_list = [
        os.path.join(graphs_dir, 'structured-type1-100nodes.txt'),
        os.path.join(graphs_dir, 'structured-type1-400nodes.txt'),
    ]

    for filename in graph_list:
        graph = Graph()
        graph.add_from_text(filename)
        experiment(graph, answer)
