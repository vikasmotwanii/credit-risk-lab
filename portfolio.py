"""Generate, validate and analyse fictional corporate loans."""

import random

import pandas as pd

from risk import SCENARIOS

COLUMNS = ["loan_id", "sector", "ead_eur", "pd_pct", "lgd_pct"]
MAX_ROWS = 5000
SECTOR_ASSUMPTIONS = {
    "Real estate": (4.0, 45),
    "Manufacturing": (3.0, 40),
    "Technology": (3.5, 45),
    "Retail": (5.0, 50),
    "Healthcare": (1.5, 30),
    "Energy": (3.0, 40),
}


def generate_loans(count=500, seed=42):
    """Fixed-seed fictional corporate loans, one row per facility."""
    rng = random.Random(seed)
    rows = []
    sectors = list(SECTOR_ASSUMPTIONS)
    for i in range(count):
        sector = rng.choices(sectors, weights=[25, 20, 15, 15, 15, 10])[0]
        base_pd, lgd = SECTOR_ASSUMPTIONS[sector]
        rows.append({
            "loan_id": f"L{i + 1:04}",
            "sector": sector,
            "ead_eur": rng.randint(10, 500) * 10000,
            "pd_pct": round(base_pd * rng.uniform(0.5, 1.8), 2),
            "lgd_pct": round(lgd + rng.uniform(-10, 10), 2),
        })
    return pd.DataFrame(rows, columns=COLUMNS)


def validate_loans(table):
    """Check all rows before accepting a portfolio. Percentages use 0–100."""
    if set(table.columns) != set(COLUMNS) or len(table.columns) != len(COLUMNS):
        raise ValueError("CSV must contain exactly: " + ", ".join(COLUMNS))
    if not 1 <= len(table) <= MAX_ROWS:
        raise ValueError(f"Upload between 1 and {MAX_ROWS:,} loans.")
    data = table[COLUMNS].copy()
    for col in ["loan_id", "sector"]:
        data[col] = data[col].fillna("").astype(str).str.strip()
        invalid = (data[col].eq("") | data[col].str.len().gt(80)
                   | data[col].str.startswith(("=", "+", "-", "@"))
                   | data[col].str.contains(r"[\r\n\t]", regex=True))
        if invalid.any():
            raise ValueError(f"{col}: use non-empty text (up to 80 characters), not spreadsheet formulas.")
    if data["loan_id"].duplicated().any():
        raise ValueError("Loan IDs must be unique.")
    for col in ["ead_eur", "pd_pct", "lgd_pct"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        upper = 1e12 if col == "ead_eur" else 100
        if not data[col].between(0, upper).all():
            raise ValueError(f"{col}: enter finite numbers from 0 to {upper:g}.")
    if data["ead_eur"].sum() <= 0:
        raise ValueError("The portfolio must have positive total exposure.")
    return data


def read_loans(csv_file):
    """Read the exact CSV schema, preserving IDs including leading zeroes."""
    try:
        table = pd.read_csv(csv_file, dtype=str, keep_default_na=False, encoding="utf-8-sig",
                            nrows=MAX_ROWS + 1)
    except (UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise ValueError("Could not read the CSV. Use a UTF-8 comma-separated file.") from exc
    if not isinstance(table.index, pd.RangeIndex):
        raise ValueError("CSV rows must match the header.")
    return validate_loans(table)


def scenario_loss(loans, pd_multiplier=1, lgd_increase=0):
    """Return one loss per loan using a common scenario; EAD stays fixed."""
    pd_stress = (loans["pd_pct"] * pd_multiplier).clip(0, 100)
    lgd_stress = (loans["lgd_pct"] + lgd_increase).clip(0, 100)
    return loans["ead_eur"] * pd_stress / 100 * lgd_stress / 100


def analyse_loans(loans):
    """Calculate base, adverse and severe loss for every loan."""
    result = loans.copy()
    for name, multiplier, increase in SCENARIOS:
        result[f"{name.lower()}_el_eur"] = scenario_loss(loans, multiplier, increase)
    return result


def sector_summary(results):
    """Exposure share and expected loss by sector."""
    totals = results.groupby("sector", as_index=False)[
        ["ead_eur", "base_el_eur", "adverse_el_eur", "severe_el_eur"]
    ].sum()
    totals["exposure_share"] = totals["ead_eur"] / totals["ead_eur"].sum()
    return totals.sort_values("ead_eur", ascending=False)


def sensitivity(loans):
    """Portfolio expected loss across PD multipliers and LGD point shocks."""
    rows = []
    for multiplier in [0.5, 1, 1.5, 2, 2.5, 3]:
        for increase in [0, 5, 10, 15, 20, 25]:
            rows.append({"PD multiplier": multiplier, "LGD increase (pp)": increase,
                         "Expected loss (€)": scenario_loss(loans, multiplier, increase).sum()})
    return pd.DataFrame(rows)


def loan_concentration(results, limit=10):
    """Return top exposure share and loans with the largest base loss."""
    total_exposure = results["ead_eur"].sum()
    total_loss = results["base_el_eur"].sum()
    exposure_share = results["ead_eur"].nlargest(limit).sum() / total_exposure
    ranked = results.sort_values(
        ["base_el_eur", "loan_id"], ascending=[False, True]
    ).head(limit).copy()
    ranked["exposure_share"] = ranked["ead_eur"] / total_exposure
    ranked["base_loss_share"] = ranked["base_el_eur"] / total_loss if total_loss > 0 else 0.0
    return exposure_share, ranked
