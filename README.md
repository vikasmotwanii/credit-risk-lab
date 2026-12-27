# Credit Risk Lab

**Live dashboard:** [Launch Credit Risk Lab](https://credit-risk-lab-1.streamlit.app/)

An interactive credit risk and stress testing dashboard built with Python and Streamlit. The idea is to see how a deterioration in borrowing conditions can affect the expected loss on a loan.

## How it works

The model calculates a simple one-year expected loss:

**Expected loss = Exposure at Default (EAD) × Probability of Default (PD) × Loss Given Default (LGD)**

- EAD is the amount exposed if the borrower defaults.
- PD is the estimated probability of default over the chosen one-year horizon.
- LGD is the proportion of exposure lost in the event of default, after recoveries.

For a hypothetical €100,000 loan, the default assumptions produce the following results:

| Scenario | PD | LGD | Expected loss |
|---|---:|---:|---:|
| Base | 5.0% | 40% | €2,000 |
| Adverse | 7.5% | 50% | €3,750 |
| Severe | 12.5% | 60% | €7,500 |

Under the severe scenario, the expected loss rises by €5,500 relative to base. The dashboard lets you change EAD, PD and LGD to see how the results respond.

The adverse scenario multiplies PD by 1.5 and adds 10 percentage points to LGD. The severe scenario multiplies PD by 2.5 and adds 20 percentage points to LGD. Both inputs are capped at 100%; exposure remains fixed.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address displayed in the terminal.

## Project files

- `risk.py`: expected loss calculation and stress scenarios.
- `app.py`: interactive dashboard with a scenario chart and results table.
- `tests/test_risk.py`: automated checks for the model.

Run the model tests with:

```bash
python -m unittest discover -s tests -v
```

## Limitations

This model uses hypothetical inputs and illustrative stress assumptions. It does not estimate PD or LGD from real credit data, discount losses, model portfolio correlations or calculate IFRS 9 provisions or regulatory capital. Its purpose is to demonstrate the basic relationship between credit risk parameters and expected loss.

**Vikas Motwani**
