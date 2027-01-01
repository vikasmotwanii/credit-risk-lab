import altair as alt
import pandas as pd
import streamlit as st

from portfolio import (analyse_loans, generate_loans, read_loans,
                       sector_summary, sensitivity, loan_concentration, MAX_ROWS)
from risk import SCENARIOS, stress_test

st.set_page_config(page_title="Credit Risk Lab", page_icon="📊", layout="wide")
st.title("Credit Risk Lab")
st.caption("Corporate credit portfolio and stress testing · Vikas Motwani")

NAMES = [name for name, _, _ in SCENARIOS]
COLORS = ["#368D8A", "#DEA44B", "#C96363"]


def euro(value):
    return f"€{value:,.0f}"


def scenario_chart(table):
    chart = alt.Chart(table).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("Scenario:N", sort=NAMES, title=None),
        y=alt.Y("Expected loss (€):Q", axis=alt.Axis(format="~s")),
        color=alt.Color("Scenario:N", scale=alt.Scale(domain=NAMES, range=COLORS), legend=None),
        tooltip=[alt.Tooltip("Scenario:N"), alt.Tooltip("Expected loss (€):Q", format=",.2f")],
    ).properties(height=270)
    st.altair_chart(chart, width="stretch")


def scenario_table(table):
    st.dataframe(table, hide_index=True, width="stretch",
                 column_config={"Expected loss (€)": st.column_config.NumberColumn(format="€%.2f")})


def single_loan():
    st.subheader("Loan assumptions")
    a, b, c = st.columns(3)
    exposure = a.number_input("Exposure at Default (€)", min_value=0.0, value=100000.0,
                              step=1000.0, format="%.0f")
    pd_pct = b.slider("Probability of Default (%)", 0.0, 100.0, 5.0, 0.5)
    lgd_pct = c.slider("Loss Given Default (%)", 0.0, 100.0, 40.0, 1.0)
    results = pd.DataFrame(stress_test(exposure, pd_pct, lgd_pct))
    base, adverse, severe = results["Expected loss (€)"]
    a, b, c = st.columns(3)
    a.metric("Base expected loss", euro(base))
    b.metric("Adverse expected loss", euro(adverse), f"+{euro(adverse-base)} vs base", delta_color="inverse")
    c.metric("Severe expected loss", euro(severe), f"+{euro(severe-base)} vs base", delta_color="inverse")
    st.subheader("Expected loss by scenario")
    scenario_chart(results)
    st.subheader("Scenario breakdown")
    scenario_table(results)


def sector_chart(sectors):
    long = sectors.melt(id_vars="sector", value_vars=["ead_eur", "base_el_eur"],
                        var_name="Measure", value_name="Amount")
    long["Measure"] = long["Measure"].map({"ead_eur": "Exposure", "base_el_eur": "Base expected loss"})
    order = sectors["sector"].tolist()
    a, b = st.columns(2)
    for panel, metric, color in [(a, "Exposure", "#368D8A"), (b, "Base expected loss", "#C96363")]:
        with panel:
            st.markdown(f"**{metric} by sector**")
            subset = long[long["Measure"] == metric].head(20)
            chart = alt.Chart(subset).mark_bar(color=color, cornerRadiusEnd=3).encode(
                y=alt.Y("sector:N", sort=order[:20], title=None),
                x=alt.X("Amount:Q", title="EUR", axis=alt.Axis(format="~s")),
                tooltip=["sector:N", alt.Tooltip("Amount:Q", format=",.2f")],
            ).properties(height=260)
            st.altair_chart(chart, width="stretch")
    if len(sectors) > 20:
        st.caption("Charts show the 20 largest sectors by exposure; the table includes all sectors.")


def portfolio_view(results):
    total = results["ead_eur"].sum()
    base = results["base_el_eur"].sum()
    a, b, c, d = st.columns(4)
    a.metric("Loans", f"{len(results):,}")
    b.metric("Total exposure", euro(total))
    c.metric("Base expected loss", euro(base))
    d.metric("Expected loss rate", f"{base / total:.2%}")
    sectors = sector_summary(results)
    top = sectors.iloc[0]
    st.caption(f"Largest sector: {top['sector']} ({top['exposure_share']:.1%} of exposure).")
    sector_chart(sectors)
    st.subheader("Sector concentration")
    display = sectors.copy()
    display["exposure_share"] *= 100
    st.dataframe(display, hide_index=True, width="stretch", column_config={
        "sector": "Sector", "ead_eur": st.column_config.NumberColumn("Exposure (€)", format="€%.0f"),
        "exposure_share": st.column_config.NumberColumn("Share (%)", format="%.2f%%"),
        "base_el_eur": st.column_config.NumberColumn("Base EL (€)", format="€%.0f"),
        "adverse_el_eur": st.column_config.NumberColumn("Adverse EL (€)", format="€%.0f"),
        "severe_el_eur": st.column_config.NumberColumn("Severe EL (€)", format="€%.0f"),
    })
    st.subheader("Loan concentration")
    count = min(10, len(results))
    exposure_share, ranked = loan_concentration(results, count)
    a, b = st.columns(2)
    a.metric(f"Top {count} loans by exposure", f"{exposure_share:.1%}")
    b.metric(f"Top {count} loans' share of base loss",
             f"{ranked['base_loss_share'].sum():.1%}" if base > 0 else "N/A")
    st.caption("Ranked separately by base expected loss; shares use the full portfolio as the denominator.")
    watchlist = ranked[["loan_id", "sector", "ead_eur", "base_el_eur", "exposure_share", "base_loss_share"]].copy()
    watchlist["exposure_share"] *= 100
    watchlist["base_loss_share"] *= 100
    st.dataframe(watchlist, hide_index=True, width="stretch", column_config={
        "loan_id": "Loan ID", "sector": "Sector",
        "ead_eur": st.column_config.NumberColumn("Exposure (€)", format="€%.0f"),
        "base_el_eur": st.column_config.NumberColumn("Base EL (€)", format="€%.0f"),
        "exposure_share": st.column_config.NumberColumn("Exposure share (%)", format="%.2f"),
        "base_loss_share": st.column_config.NumberColumn("Base loss share (%)", format="%.2f"),
    })
    st.subheader("Loan book")
    st.dataframe(results, hide_index=True, width="stretch", height=330,
                 column_config={"ead_eur": st.column_config.NumberColumn(format="€%.0f"),
                                "pd_pct": st.column_config.NumberColumn(format="%.2f%%"),
                                "lgd_pct": st.column_config.NumberColumn(format="%.2f%%")})
    st.download_button("Download loan results (CSV)", results.to_csv(index=False).encode("utf-8"),
                       "credit_risk_results.csv", "text/csv")


def portfolio_stress(loans, results):
    st.subheader("Portfolio expected loss under stress")
    summary = pd.DataFrame({
        "Scenario": NAMES,
        "Expected loss (€)": [results[f"{name.lower()}_el_eur"].sum() for name in NAMES],
    })
    base = summary["Expected loss (€)"].iloc[0]
    cols = st.columns(3)
    for column, row in zip(cols, summary.to_dict("records")):
        loss = row["Expected loss (€)"]
        delta = None if row["Scenario"] == "Base" else f"+{euro(loss-base)} vs base"
        column.metric(row["Scenario"], euro(loss), delta, delta_color="inverse")
    scenario_chart(summary)
    summary["Increase vs base (€)"] = summary["Expected loss (€)"] - base
    scenario_table(summary)
    st.subheader("PD / LGD sensitivity")
    st.caption("Each cell is total expected loss with a common PD multiplier and LGD increase in percentage points.")
    grid = sensitivity(loans)
    grid["Loss label"] = grid["Expected loss (€)"].map(lambda x: f"€{x/1e6:.2f}m" if x >= 1e6 else euro(x))
    heat = alt.Chart(grid).encode(
        x=alt.X("LGD increase (pp):O", title="LGD increase (percentage points)"),
        y=alt.Y("PD multiplier:O", sort="descending"),
        tooltip=["PD multiplier:Q", "LGD increase (pp):Q",
                 alt.Tooltip("Expected loss (€):Q", format=",.2f")],
    )
    rect = heat.mark_rect().encode(color=alt.Color("Expected loss (€):Q", scale=alt.Scale(scheme="yelloworangered")))
    labels = heat.mark_text(fontSize=11).encode(text="Loss label:N",
        color=alt.condition(alt.datum["Expected loss (€)"] > grid["Expected loss (€)"].max() * 0.65,
                            alt.value("white"), alt.value("#172D38")))
    st.altair_chart((rect + labels).properties(height=320), width="stretch")
    st.download_button("Download sensitivity table (CSV)", grid.drop(columns="Loss label").to_csv(index=False),
                       "credit_risk_sensitivity.csv", "text/csv")


@st.cache_data
def sample_loans():
    return generate_loans()


loan_tab, portfolio_tab, stress_tab = st.tabs(["Loan calculator", "Portfolio analysis", "Stress testing"])
with loan_tab:
    single_loan()

with st.sidebar:
    st.header("Portfolio data")
    source = st.radio("Data source", ["Sample portfolio", "Upload CSV"])
    st.caption("Use fictional data only. Do not upload confidential loan records.")
    sample = sample_loans()
    st.download_button("Download sample CSV", sample.to_csv(index=False), "sample_loans.csv", "text/csv")
    loans = sample
    if source == "Upload CSV":
        upload = st.file_uploader("Upload loan portfolio", type=["csv"])
        st.caption(f"Up to {MAX_ROWS:,} rows; PD and LGD are percentages (0–100).")
        loans = None
        if upload:
            try:
                if upload.size > 2 * 1024 * 1024:
                    raise ValueError("CSV must be smaller than 2 MB.")
                loans = read_loans(upload)
                st.success(f"{len(loans):,} loans loaded.")
            except ValueError as exc:
                st.error(str(exc))

if loans is None:
    with portfolio_tab:
        st.info("Upload a valid CSV or select the sample portfolio.")
    with stress_tab:
        st.info("Choose portfolio data to calculate stress losses.")
else:
    results = analyse_loans(loans)
    with portfolio_tab:
        portfolio_view(results)
    with stress_tab:
        portfolio_stress(loans, results)

with st.expander("How it works"):
    st.markdown("""
**Expected loss = EAD × PD × LGD** (PD and LGD expressed as decimals).

- Base: the original loan assumptions.
- Adverse: PD × 1.5 and LGD +10 percentage points.
- Severe: PD × 2.5 and LGD +20 percentage points.

PD and LGD are capped at 100%; exposure stays fixed. Portfolio expected loss
is the sum of individual loan losses. Sector share is sector EAD divided by total EAD.
""")
st.caption("Hypothetical one-year inputs and illustrative stress factors. Not an IFRS 9 or regulatory capital model.")
