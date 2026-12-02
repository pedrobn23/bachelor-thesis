"""
Module that implements function closest_string
and minimum_distance. Solves closest string
problem. Requires bitarray package.
"""

import logging
from bitarray import bitarray
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from SATreduce import utility as ut


def closest_string(bitarray_list, distance=4):
    """
    Return whether a bitarray exists at Hamming distance at most 'distance'
    from every bitarray in bitarray_list.

    Use example:
    s1 = bitarray('0010')
    s2 = bitarray('0011')
    closest_string([s1, s2], distance=0)
    > False
    closest_string([s1, s2], distance=1)
    > True
    """
    if not bitarray_list:
        raise ValueError('bitarray_list must not be empty')
    if distance < 0:
        raise ValueError('Distance must be a non-negative integer')

    length = max(len(bit_arr) for bit_arr in bitarray_list)
    if distance >= length:
        return True

    logging.info('\nCodifying SAT Solver...')
    vpool = IDPool()
    local_list = bitarray_list.copy()

    logging.info(' -> Codifying: normalizing strings')
    for index, bitarr in enumerate(bitarray_list):
        aux = (length - len(bitarr)) * bitarray('0')
        local_list[index] = bitarr + aux

    logging.info(' -> Codifying: imposing distance condition')
    for index, _ in enumerate(local_list):
        for pos in range(length):
            vpool.id(ut.xvar(index, pos))

    for pos in range(length):
        vpool.id(ut.yvar(pos))

    for index, _ in enumerate(local_list):
        for pos in range(length):
            vpool.id(ut.zvar(index, pos))

    with Solver(name='mcm') as solver:
        for index, _ in enumerate(local_list):
            for pos in range(length):
                for clause in ut.triple_equal(ut.xvar(index, pos),
                                              ut.yvar(pos),
                                              ut.zvar(index, pos),
                                              vpool=vpool):
                    solver.add_clause(clause)
            cnf = CardEnc.atleast(
                lits=[vpool.id(ut.zvar(index, pos)) for pos in range(length)],
                bound=length - distance,
                vpool=vpool)
            solver.append_formula(cnf)

        logging.info(' -> Codifying: Words Value')
        assumptions = []
        for index, word in enumerate(local_list):
            for pos in range(length):
                assumptions.append(
                    vpool.id(ut.xvar(index, pos)) * (-1)**(not word[pos]))

        logging.info('Running SAT Solver...')
        return solver.solve(assumptions=assumptions)


def minimum_distance(bitarray_list):
    """
    Using binary search, return the minimum Hamming distance
    of the closest string to bitarray_list.

    Use example:
    s1 = bitarray('0010')
    s2 = bitarray('0011')
    minimum_distance([s1, s2])
    > 1
    """
    if not bitarray_list:
        raise ValueError('bitarray_list must not be empty')

    low = 0
    high = max(len(bit_arr) for bit_arr in bitarray_list)

    while low < high:
        mid = (low + high) // 2
        if closest_string(bitarray_list, mid):
            high = mid
        else:
            low = mid + 1

    return low
