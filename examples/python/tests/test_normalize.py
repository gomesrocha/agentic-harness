import unittest
from src.normalize import normalize


class RegressionTest(unittest.TestCase):
    def test_already_normalized(self):
        self.assertEqual(normalize("ana"), "ana")
