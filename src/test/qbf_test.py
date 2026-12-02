"""
Module that implements automatic test cases for
NaiveQBF class.
"""

from unittest import TestCase, main
from SATreduce.qbf import NaiveQBF


class QBFTestCase(TestCase):
    """
    Test Class for NaiveQBF class.
    """

    def test_quantifier_order(self):
        # forall x1, exists x2: (x1 <-> x2) is True
        q1 = NaiveQBF()
        q1.add_quantifiers(-1)
        q1.add_quantifiers(2)
        q1.append_formula([[-1, 2], [1, -2]])
        self.assertTrue(q1.solve())

        # exists x2, forall x1: (x1 <-> x2) is False
        q2 = NaiveQBF()
        q2.add_quantifiers(2)
        q2.add_quantifiers(-1)
        q2.append_formula([[-1, 2], [1, -2]])
        self.assertFalse(q2.solve())

    def test_existential_false_branch(self):
        # exists x1: (~x1) is True
        q = NaiveQBF()
        q.add_quantifiers(1)
        q.add_clause([-1])
        self.assertTrue(q.solve())

    def test_universal_tautology_and_unsat(self):
        q_true = NaiveQBF()
        q_true.add_quantifiers(-1)
        q_true.add_clause([1, -1])
        self.assertTrue(q_true.solve())

        q_false = NaiveQBF()
        q_false.add_quantifiers(-1)
        q_false.add_clause([1])
        self.assertFalse(q_false.solve())

    def test_duplicate_and_zero_quantifiers(self):
        q = NaiveQBF()
        q.add_quantifiers(1)
        with self.assertRaises(ValueError):
            q.add_quantifiers(1)
        with self.assertRaises(ValueError):
            q.add_quantifiers(-1)
        with self.assertRaises(ValueError):
            q.add_quantifiers(0)

    def test_propagate_literal_removes_opposite_quantifier(self):
        # forall x1: x1 is False, but after propagating x1=True it becomes True
        q = NaiveQBF()
        q.add_quantifiers(-1)
        q.add_clause([1])
        q.propagate_literal(1)
        self.assertEqual(q.quantifiers, [])
        self.assertTrue(q.solve())

    def test_negate(self):
        # exists x1: x1 is True -> negated: forall x1: ~x1 is False
        q = NaiveQBF()
        q.add_quantifiers(1)
        q.add_clause([1])
        self.assertTrue(q.solve())
        q.negate()
        self.assertFalse(q.solve())


if __name__ == '__main__':
    main()
