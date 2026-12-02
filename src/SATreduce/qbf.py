"""
Module that implements QBF resolution.
"""

from pysat.solvers import Solver
from pysat.formula import CNF


class NaiveQBF:
    """
    This class works as a skeleton in order to define a QBF solver based on SAT.
    """

    def __init__(self):
        """
        Constructor of the class. Always creates an empty solver.
        """
        self.formula = CNF()
        self.quantifiers = []
        self.propagate = []

    def append_formula(self, formula):
        """
        Append a formula (seen as a list of clauses) to the solver.
        """
        for clause in formula:
            self.formula.append(clause)

    def propagate_literal(self, variable):
        """
        Add a literal to be propagated and remove its variable from quantifiers.
        """
        if variable == 0:
            raise ValueError('Variable must be a non-zero integer')
        self.propagate.append(variable)
        if variable in self.quantifiers:
            self.quantifiers.remove(variable)
        if -variable in self.quantifiers:
            self.quantifiers.remove(-variable)

    def add_clause(self, clause):
        """
        Add a clause to the formula.
        """
        self.formula.append(clause)

    def add_quantifiers(self, quantifier):
        """
        Add a quantifier to the quantifiers list (outermost to innermost).
        Quantifiers are represented as non-zero integers. A positive
        quantifier is interpreted as exists, while a negative quantifier
        is interpreted as for all.
        """
        if quantifier == 0:
            raise ValueError('Quantifier must be a non-zero integer')
        if quantifier in self.quantifiers or -quantifier in self.quantifiers:
            raise ValueError('A variable can not be quantified twice')

        self.quantifiers.append(quantifier)

    def negate(self):
        """
        Negate the formula along with the quantifiers list.
        """
        for lit in self.propagate:
            self.formula.append([lit])
        self.propagate = []
        self.formula = self.formula.negate()
        self.quantifiers = [-quant for quant in self.quantifiers]

    @staticmethod
    def __solve(quantifiers, solver, propagate):
        """
        Private method that implements the recursion that solves the problem.
        """
        if quantifiers:
            quantifier = quantifiers[0]
            rest = quantifiers[1:]

            if quantifier < 0:
                return (NaiveQBF.__solve(rest, solver, propagate + [quantifier])
                        and NaiveQBF.__solve(rest, solver, propagate + [-quantifier]))
            return (NaiveQBF.__solve(rest, solver, propagate + [quantifier])
                    or NaiveQBF.__solve(rest, solver, propagate + [-quantifier]))

        return solver.solve(assumptions=propagate)

    def solve(self):
        """
        Solve the associated quantified boolean formula.
        """
        with Solver(name='cd') as solver:
            solver.append_formula(self.formula)
            return NaiveQBF.__solve(self.quantifiers, solver, list(self.propagate))
