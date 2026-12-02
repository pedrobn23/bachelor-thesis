"""
Module that implements automatic test cases for
closest_string module.
"""

from unittest import TestCase, main
from SATreduce import closest_string as cs
from bitarray import bitarray


class ClosestStringTestCase(TestCase):
    """
    Test Class for closest_string module.
    """

    def setUp(self):
        self.s1 = bitarray('010111')
        self.s2 = bitarray('010101')

        self.s3 = bitarray('101')
        self.s4 = bitarray('010')

    def test_closest_string(self):
        # True minimum distance is 3 (e.g. witness '110100' has distances [3, 2, 3, 2])
        for index, elem in enumerate([False, False, False, True, True]):
            self.assertEqual(
                cs.closest_string([self.s1, self.s2, self.s3, self.s4],
                                  index),
                elem)

    def test_minimum_distance(self):
        self.assertEqual(
            cs.minimum_distance([self.s1, self.s2, self.s3, self.s4]), 3)

    def test_edge_cases(self):
        # Identical strings have minimum distance 0
        self.assertEqual(cs.minimum_distance([self.s1, self.s1.copy()]), 0)
        # Distance larger than string length is trivially satisfiable
        self.assertTrue(
            cs.closest_string([self.s1, self.s2, self.s3, self.s4], distance=10))
        with self.assertRaises(ValueError):
            cs.closest_string([self.s1], distance=-1)
        with self.assertRaises(ValueError):
            cs.closest_string([])
        with self.assertRaises(ValueError):
            cs.minimum_distance([])


if __name__ == '__main__':
    main()
