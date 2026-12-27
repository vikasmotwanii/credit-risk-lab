"""Expected loss and illustrative credit stress scenarios."""

from math import isfinite


def expected_loss(exposure, pd_percent, lgd_percent):
    """Calculate expected loss in euros using percentages from 0 to 100."""
    if not isfinite(exposure) or exposure < 0:
        raise ValueError("Exposure must be a non-negative finite amount.")
    for value in (pd_percent, lgd_percent):
        if not isfinite(value) or not 0 <= value <= 100:
            raise ValueError("PD and LGD must be between 0 and 100.")
    return exposure * (pd_percent / 100) * (lgd_percent / 100)


def stress_test(exposure, pd_percent, lgd_percent):
    """Hold exposure fixed and increase PD and LGD under stress."""
    expected_loss(exposure, pd_percent, lgd_percent)
    scenarios = [
        ("Base", 1.0, 0),
        ("Adverse", 1.5, 10),
        ("Severe", 2.5, 20),
    ]
    results = []
    for name, pd_multiplier, lgd_increase in scenarios:
        stressed_pd = min(100, pd_percent * pd_multiplier)
        stressed_lgd = min(100, lgd_percent + lgd_increase)
        results.append({
            "Scenario": name,
            "PD (%)": stressed_pd,
            "LGD (%)": stressed_lgd,
            "Expected loss (€)": expected_loss(exposure, stressed_pd, stressed_lgd),
        })
    return results
