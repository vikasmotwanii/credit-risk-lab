import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_dashboard_and_controls(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs],
                         ["Loan calculator", "Portfolio analysis", "Stress testing"])
        self.assertEqual(app.metric[0].value, "€2,000")
        self.assertEqual(app.metric[3].value, "500")
        self.assertGreaterEqual(len(app.get("vega_lite_chart")), 5)
        app.slider[0].set_value(10).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "€4,000")
        app.radio[0].set_value("Upload CSV").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "€4,000")
        self.assertEqual(len(app.info), 2)
        app.radio[0].set_value("Sample portfolio").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[3].value, "500")


if __name__ == "__main__":
    unittest.main()
