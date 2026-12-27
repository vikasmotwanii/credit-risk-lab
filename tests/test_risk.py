import unittest

from risk import expected_loss, stress_test


class CreditRiskTests(unittest.TestCase):
    def test_base_loss(self):
        self.assertAlmostEqual(expected_loss(100000, 5, 40), 2000)

    def test_scenario_losses(self):
        results = stress_test(100000, 5, 40)
        for row, expected in zip(results, [2000, 3750, 7500]):
            self.assertAlmostEqual(row["Expected loss (€)"], expected)

    def test_probability_and_loss_are_capped(self):
        result = stress_test(100000, 80, 95)[-1]
        self.assertEqual(result["PD (%)"], 100)
        self.assertEqual(result["LGD (%)"], 100)
        self.assertEqual(result["Expected loss (€)"], 100000)

    def test_zero_exposure(self):
        self.assertTrue(all(row["Expected loss (€)"] == 0
                            for row in stress_test(0, 25, 50)))

    def test_invalid_inputs(self):
        for inputs in [(-1, 5, 40), (100, -1, 40), (100, 5, 101),
                       (float("nan"), 5, 40)]:
            with self.assertRaises(ValueError):
                expected_loss(*inputs)


if __name__ == "__main__":
    unittest.main()
