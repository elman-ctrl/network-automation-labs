import unittest
from ipaddress import IPv4Network
from plan import allocate


class PlannerTests(unittest.TestCase):
    def test_boundary_sizes(self):
        for n in range(1, 254):
            row = allocate("10.0.0.0/24", [(1, "Lab", n)])[0]
            size = IPv4Network(row["subnet"]).num_addresses
            self.assertLess(size // 2, n + 3)
            self.assertGreaterEqual(row["spare"], 0)

    def test_exact_fit(self):
        rows = [(2, "B", 1), (1, "A", 5), (3, "C", 1)]
        result = allocate("10.0.0.0/28", rows)
        self.assertEqual(result[-1]["dhcp"], "10.0.0.14-10.0.0.14")
        self.assertEqual(result, allocate("10.0.0.0/28", reversed(rows)))

    def test_overflow(self):
        with self.assertRaises(ValueError):
            allocate("10.0.0.0/24", [(1, "Lab", 254)])

    def test_invalid_inventory(self):
        for rows in ([], [(1, "X", 1)] * 2, [(4095, "X", 1)], [(2, "Y", 0)]):
            with self.assertRaises(ValueError):
                allocate("10.0.0.0/24", rows)
