# Credit Risk Lab

**Live dashboard:** [Launch Credit Risk Lab](https://credit-risk-lab-1.streamlit.app/)

A Python and Streamlit dashboard for analysing credit risk on individual loans and a fictional corporate loan portfolio.

## Dashboard

- **Loan calculator:** change EAD, PD and LGD to calculate expected loss under three scenarios.
- **Portfolio analysis:** 500 simulated corporate loans across six sectors, with exposure, expected loss, sector concentration and the ten facilities contributing most to base expected loss.
- **Stress testing:** compare total expected loss across scenarios and use the sensitivity heatmap to see how simultaneous PD and LGD shocks affect losses.
- **CSV:** download the sample loan book, upload a compatible fictional portfolio, and export loan-level results or the sensitivity table.

## Method

One-year expected loss = EAD × PD × LGD, where PD and LGD are percentages converted to decimals. EAD is exposure at default, PD is probability of default and LGD is the proportion lost after recoveries.

| Scenario | PD | LGD |
|---|---|---|
| Base | Original | Original |
| Adverse | ×1.5 | +10 percentage points |
| Severe | ×2.5 | +20 percentage points |

PD and LGD are capped at 100%; EAD stays fixed. For a €100,000 loan with PD of 5% and LGD of 40%, the three expected losses are €2,000, €3,750 and €7,500.

Portfolio expected loss is the sum of loan-level losses. Expected loss rate is total base loss divided by total exposure. Sector concentration is sector exposure divided by portfolio exposure. Loan concentration shows the share of exposure in the ten largest facilities and separately ranks the ten largest contributors to base expected loss. The heatmap varies PD multipliers and LGD increases across the entire portfolio.

The sample loan book is generated with a fixed seed, not from real bank data. Sector weights, PD and LGD ranges are illustrative. With the default 500 loans, total exposure is about €1.31 billion; base, adverse and severe expected losses are €22.67m, €41.69m and €82.28m respectively.

## CSV format

Use a UTF-8 comma-separated file with exactly these five columns:

```csv
loan_id,sector,ead_eur,pd_pct,lgd_pct
L0001,Manufacturing,100000,5,40
L0002,Energy,200000,3,45
```

PD and LGD are percentages from 0 to 100. EAD is in euros (0 to €1 trillion per row, positive portfolio total). Loan IDs must be unique. Each upload can contain 1–5,000 loans and must be under 2 MB. Blank values, invalid numbers and spreadsheet formulas in IDs or sector names are rejected. Only upload fictional data.

The loan results export includes the three additional expected loss columns; use the original five input columns when uploading again.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Files

- `risk.py`: single-loan calculation and scenario assumptions.
- `portfolio.py`: synthetic loan generation, validation, portfolio and sector calculations.
- `app.py`: dashboard and CSV controls.
- `tests/`: tests for the calculations, CSV validation and dashboard.

## Limitations

This is a simple educational model, not an IFRS 9 provisioning or regulatory capital calculation. PD and LGD are inputs, not estimated from historical defaults. The stress factors are illustrative and do not model borrower correlations, maturity, discounting or changes in exposure.

**Vikas Motwani**
