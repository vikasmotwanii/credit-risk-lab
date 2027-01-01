import unittest
from io import StringIO

import pandas as pd

from portfolio import (analyse_loans, generate_loans, read_loans,
                       sector_summary, sensitivity, validate_loans, loan_concentration)


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.loans = pd.DataFrame({
            "loan_id": ["001", "002"], "sector": ["Retail", "Energy"],
            "ead_eur": [100000, 200000], "pd_pct": [5, 10], "lgd_pct": [40, 50],
        })

    def test_sample(self):
        loans = generate_loans()
        self.assertEqual(len(loans), 500)
        self.assertEqual(loans.sector.nunique(), 6)
        self.assertTrue(loans.loan_id.is_unique)
        pd.testing.assert_frame_equal(loans, generate_loans())
        validate_loans(loans)

    def test_exact_portfolio_losses(self):
        rows = analyse_loans(self.loans)
        self.assertAlmostEqual(rows.base_el_eur.sum(), 12000)
        self.assertAlmostEqual(rows.adverse_el_eur.sum(), 21750)
        self.assertAlmostEqual(rows.severe_el_eur.sum(), 42500)

    def test_sector_reconciliation(self):
        rows = analyse_loans(self.loans)
        sectors = sector_summary(rows)
        self.assertAlmostEqual(sectors.exposure_share.sum(), 1)
        self.assertAlmostEqual(sectors.ead_eur.sum(), rows.ead_eur.sum())
        self.assertAlmostEqual(sectors.base_el_eur.sum(), rows.base_el_eur.sum())

    def test_loan_concentration(self):
        rows = analyse_loans(self.loans)
        share, ranked = loan_concentration(rows, limit=1)
        self.assertAlmostEqual(share, 2 / 3)
        self.assertEqual(ranked.iloc[0]["loan_id"], "002")
        self.assertAlmostEqual(ranked.iloc[0]["base_loss_share"], 10000 / 12000)
        _, zero_loss = loan_concentration(analyse_loans(self.loans.assign(pd_pct=0)))
        self.assertTrue(zero_loss["base_loss_share"].eq(0).all())

    def test_sensitivity_matches_base_and_severe(self):
        grid = sensitivity(self.loans)
        self.assertEqual(len(grid), 36)
        for multiplier, increase, expected in [(1, 0, 12000), (2.5, 20, 42500)]:
            cell = grid[(grid["PD multiplier"] == multiplier) &
                        (grid["LGD increase (pp)"] == increase)]
            self.assertAlmostEqual(cell["Expected loss (€)"].iloc[0], expected)

    def test_csv_round_trip(self):
        result = read_loans(StringIO(self.loans.to_csv(index=False)))
        self.assertEqual(result.loan_id.tolist(), ["001", "002"])
        pd.testing.assert_frame_equal(result, self.loans)

    def test_bad_rows(self):
        for col, value in [("ead_eur", -1), ("pd_pct", 101), ("lgd_pct", "inf"),
                           ("loan_id", "=1+1"), ("sector", ""), ("loan_id", "002")]:
            bad = self.loans.copy().astype(object)
            bad.loc[0, col] = value
            with self.subTest(col=col, value=value), self.assertRaises(ValueError):
                validate_loans(bad)

    def test_invalid_csv(self):
        for raw in ["", "wrong,header\na,b", "loan_id,sector,ead_eur,pd_pct,lgd_pct\n001,A,12,5,50,extra"]:
            with self.assertRaises(ValueError):
                read_loans(StringIO(raw))

    def test_zero_total(self):
        with self.assertRaises(ValueError):
            validate_loans(self.loans.assign(ead_eur=0))

    def test_scenario_caps(self):
        result = analyse_loans(self.loans.assign(pd_pct=90, lgd_pct=95))
        self.assertTrue((result.severe_el_eur == result.ead_eur).all())


if __name__ == "__main__":
    unittest.main()
