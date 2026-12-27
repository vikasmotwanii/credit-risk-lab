import altair as alt
import pandas as pd
import streamlit as st

from risk import stress_test

st.set_page_config(page_title="Credit Risk Lab", page_icon="📊", layout="wide")
st.title("Credit Risk Lab")
st.write("Compare expected credit losses under three economic scenarios.")

with st.sidebar:
    st.header("Loan assumptions")
    exposure = st.number_input("Exposure at Default (€)", min_value=0.0,
                               value=100000.0, step=1000.0, format="%.0f")
    pd_pct = st.slider("Probability of Default (%)", 0.0, 100.0, 5.0, 0.5)
    lgd_pct = st.slider("Loss Given Default (%)", 0.0, 100.0, 40.0, 1.0)
    st.caption("Assume PD over a one-year horizon. LGD is the share of exposure lost if default occurs.")

results = pd.DataFrame(stress_test(exposure, pd_pct, lgd_pct))
base, adverse, severe = results["Expected loss (€)"]
a, b, c = st.columns(3)
a.metric("Base expected loss", f"€{base:,.0f}")
b.metric("Adverse expected loss", f"€{adverse:,.0f}", f"+€{adverse - base:,.0f} vs base", delta_color="inverse")
c.metric("Severe expected loss", f"€{severe:,.0f}", f"+€{severe - base:,.0f} vs base", delta_color="inverse")

st.subheader("Expected loss by scenario")
chart = alt.Chart(results).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
    x=alt.X("Scenario:N", sort=["Base", "Adverse", "Severe"], title=None),
    y=alt.Y("Expected loss (€):Q", title="Expected loss (€)", axis=alt.Axis(format=",.0f")),
    color=alt.Color("Scenario:N", scale=alt.Scale(
        domain=["Base", "Adverse", "Severe"],
        range=["#368D8A", "#DEA44B", "#C96363"]), legend=None),
    tooltip=["Scenario", "PD (%)", "LGD (%)", alt.Tooltip("Expected loss (€):Q", format=",.2f")],
).properties(height=290)
st.altair_chart(chart, use_container_width=True)

st.subheader("Scenario breakdown")
st.dataframe(results.style.format({
    "PD (%)": "{:.2f}", "LGD (%)": "{:.2f}", "Expected loss (€)": "€{:,.2f}"
}), hide_index=True, use_container_width=True)

with st.expander("How it works"):
    st.markdown("""
**Expected loss = EAD × PD × LGD**

- Base: the loan assumptions entered above.
- Adverse: PD × 1.5 and LGD + 10 percentage points.
- Severe: PD × 2.5 and LGD + 20 percentage points.

PD and LGD are converted to decimals in the calculation and capped at 100%.
Exposure is held constant. The stress factors are illustrative, not calibrated
forecasts or regulatory assumptions.
""")

st.caption("Portfolio project by Vikas Motwani. Hypothetical inputs only. This is a simple educational model, not a regulatory capital or IFRS 9 provisioning calculation.")
