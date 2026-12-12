"""
HFMD Early Warning Dashboard - BIT34503 Data Science, Section 3 Group 9 (UTHM)
SDG 3: Good Health and Well-being

Files needed in the same GitHub folder:
  app.py, requirements.txt, hfmd_dashboard_data.csv, model_params.json
"""
import json
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="HFMD Early Warning | SDG 3", page_icon="🩺", layout="wide")

GREEN, AMBER, RED, BLUE = "#2e9e5b", "#e3a21a", "#d64545", "#1f77b4"
ACTIONS = {
    "GREEN": "Routine weekly surveillance. No extra action needed.",
    "AMBER": "Alert kindergartens and nurseries (TASKA/TADIKA), send hand-washing reminders to parents, check clinic stock.",
    "RED": "Sanitise childcare centres, notify parents, prepare district clinics, consider closing affected classes for 10 days.",
}
LEVEL_COLOUR = {"GREEN": GREEN, "AMBER": AMBER, "RED": RED}


# ---------------------------------------------------------------- data
@st.cache_data
def load_data():
    df = pd.read_csv("hfmd_dashboard_data.csv", parse_dates=["week_ending"])
    df["week_label"] = df["week_ending"].dt.strftime("%Y-W%V") + " (ends " + df["week_ending"].dt.strftime("%d %b %Y") + ")"
    return df


@st.cache_data
def load_model():
    with open("model_params.json") as f:
        return json.load(f)


def predict(params, values):
    """Logistic Regression prediction using the saved weights (same as the notebook model)."""
    z = params["intercept"]
    for name, mean, scale, coef in zip(params["features"], params["mean"], params["scale"], params["coef"]):
        z += coef * (values[name] - mean) / scale
    return 1 / (1 + math.exp(-z))


def level_of(p, amber_cut, red_cut):
    if p >= red_cut:
        return "RED"
    if p >= amber_cut:
        return "AMBER"
    return "GREEN"


df = load_data()
params = load_model()

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Surveillance controls")
st.sidebar.caption("Region: Southern Malaysia (Johor, Melaka, Negeri Sembilan)")

y0, y1 = int(df["year"].min()), int(df["year"].max())
years = st.sidebar.slider("1. Year range", y0, y1, (y0, y1))

amber_pct = st.sidebar.slider("2. AMBER alert from (%)", 10, 90, 40, step=5)
red_pct = st.sidebar.slider("3. RED alert from (%)", amber_pct + 5, 99, max(70, amber_pct + 5), step=5)
amber_cut, red_cut = amber_pct / 100, red_pct / 100

view = df[(df["year"] >= years[0]) & (df["year"] <= years[1])].reset_index(drop=True)
view["level"] = view["risk"].apply(lambda p: level_of(p, amber_cut, red_cut))

labels = view["week_label"].tolist()
peak = int(view["cases"].idxmax())   # open on the biggest week so the demo starts on a real outbreak
week = st.sidebar.selectbox("4. Inspect a week", labels, index=peak)
i = labels.index(week)
row = view.iloc[i]

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Data:** MOH HFMD surveillance (2009–2019), Open-Meteo weather (Batu Pahat), "
    "MOE school holidays, DOSM population.\n\n**Model:** Logistic Regression, trained on 2009–2017, tested on 2018–2019."
)

# ---------------------------------------------------------------- header
st.title("SDG 3: HFMD Outbreak Early Warning & Decision Support")
st.caption("BIT34503 Data Science · Section 3 · Group 9 · UTHM — weekly hand, foot and mouth disease risk for children under 5")

prev_cases = view.iloc[i - 1]["cases"] if i > 0 else None
delta = None if prev_cases is None else f"{row['cases'] - prev_cases:+.0f} vs prior week"
c1, c2, c3, c4 = st.columns(4)
c1.metric("Cases this week", f"{int(row['cases'])}", delta, delta_color="inverse")
c2.metric("Outbreak threshold", f"{row['threshold']:.0f} cases", "rolling 52-week mean + 2 SD", delta_color="off")
c3.metric("Cases per 100k children (0–4)", f"{row['cases_per_100k_children']:.1f}")
c4.metric("Model risk for this week", f"{row['risk'] * 100:.0f}%", row["level"], delta_color="off")

colour = LEVEL_COLOUR[row["level"]]
outcome = "an outbreak week" if row["outbreak"] == 1 else "a normal week"
st.markdown(
    f"""<div style="border-left:8px solid {colour};padding:12px 16px;background:rgba(127,127,127,0.08);border-radius:6px">
    <b style="color:{colour};font-size:1.15em">{row['level']} ALERT</b> — {ACTIONS[row['level']]}<br>
    <span style="opacity:0.75">Forecast made from data up to the previous week. What actually happened: {int(row['cases'])} cases, {outcome}.
    {'School holiday week.' if row['school_holiday'] == 1 else 'School week.'}</span></div>""",
    unsafe_allow_html=True,
)
st.write("")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Fever chart", "🔍 What drives HFMD", "🤖 Model performance", "🧪 What-if simulator", "📄 Data"]
)

# ---------------------------------------------------------------- tab 1: descriptive + predictive
with tab1:
    left, right = st.columns([3, 1.2])
    with left:
        fig = go.Figure()
        for _, h in view[view["school_holiday"] == 1].iterrows():
            fig.add_vrect(x0=h["week_ending"] - pd.Timedelta(days=6), x1=h["week_ending"],
                          fillcolor=AMBER, opacity=0.15, line_width=0, layer="below")
        fig.add_trace(go.Scatter(x=view["week_ending"], y=view["cases"], name="Weekly cases",
                                 line=dict(color=BLUE, width=1.6)))
        fig.add_trace(go.Scatter(x=view["week_ending"], y=view["threshold"], name="Outbreak threshold",
                                 line=dict(color=RED, dash="dash", width=1.4)))
        ob = view[view["outbreak"] == 1]
        fig.add_trace(go.Scatter(x=ob["week_ending"], y=ob["cases"], mode="markers", name="Outbreak week",
                                 marker=dict(color=RED, size=7)))
        fig.add_vline(x=row["week_ending"], line_color="grey", line_width=1)
        fig.update_layout(height=430, margin=dict(l=10, r=10, t=40, b=10), hovermode="x unified",
                          title="Weekly HFMD cases vs outbreak threshold (shaded = school holidays)",
                          yaxis_title="Cases per week", legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=row["risk"] * 100, number={"suffix": "%"},
            title={"text": f"Outbreak risk<br><span style='font-size:0.8em'>{row['week_ending']:%d %b %Y}</span>"},
            gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#333"},
                   "steps": [{"range": [0, amber_pct], "color": GREEN},
                             {"range": [amber_pct, red_pct], "color": AMBER},
                             {"range": [red_pct, 100], "color": RED}]}))
        gauge.update_layout(height=300, margin=dict(l=20, r=20, t=70, b=10))
        st.plotly_chart(gauge, use_container_width=True)
        counts = view["level"].value_counts()
        st.markdown(
            f"**Alerts in {years[0]}–{years[1]}:**  \n"
            f"🟢 {counts.get('GREEN', 0)} green · 🟠 {counts.get('AMBER', 0)} amber · 🔴 {counts.get('RED', 0)} red"
        )

    risk_fig = go.Figure(go.Bar(x=view["week_ending"], y=view["risk"] * 100,
                                marker_color=[LEVEL_COLOUR[l] for l in view["level"]], name="Risk"))
    risk_fig.update_layout(height=230, margin=dict(l=10, r=10, t=35, b=10), title="Weekly outbreak risk (%)",
                           yaxis=dict(range=[0, 100]))
    st.plotly_chart(risk_fig, use_container_width=True)

# ---------------------------------------------------------------- tab 2: diagnostic
with tab2:
    a, b = st.columns(2)
    with a:
        school = view.loc[view["school_holiday"] == 0, "cases"].mean()
        holiday = view.loc[view["school_holiday"] == 1, "cases"].mean()
        bar = go.Figure(go.Bar(x=["School weeks", "Holiday weeks"], y=[school, holiday],
                               marker_color=[BLUE, AMBER], text=[f"{school:.1f}", f"{holiday:.1f}"],
                               textposition="outside"))
        bar.update_layout(height=360, title="Average cases per week", yaxis_title="Cases", margin=dict(t=50))
        st.plotly_chart(bar, use_container_width=True)
        if school > 0:
            st.info(f"Holiday weeks have **{(school - holiday) / school * 100:.0f}% fewer cases**: "
                    "children stop mixing at nurseries and kindergartens.")
    with b:
        lags = []
        for k in range(5):
            lags.append({"Lag (weeks)": k,
                         "Temperature": view["cases"].corr(view["temp_mean"].shift(k)),
                         "Rainfall": view["cases"].corr(view["rain_mm"].shift(k)),
                         "Humidity": view["cases"].corr(view["rh_mean"].shift(k))})
        lag_df = pd.DataFrame(lags)
        lf = go.Figure()
        for name, col in [("Temperature", RED), ("Rainfall", BLUE), ("Humidity", GREEN)]:
            lf.add_trace(go.Scatter(x=lag_df["Lag (weeks)"], y=lag_df[name], name=name, mode="lines+markers",
                                    line=dict(color=col)))
        lf.add_hline(y=0, line_color="grey")
        lf.update_layout(height=360, title="Correlation of cases with weather k weeks earlier",
                         xaxis_title="Weeks earlier", yaxis_title="Correlation (r)", margin=dict(t=50))
        st.plotly_chart(lf, use_container_width=True)
        st.caption("Temperature has a weak positive link; rainfall and humidity have almost none.")

    cols = ["cases", "temp_mean", "rain_mm", "rh_mean", "school_holiday"]
    names = ["Cases", "Temperature", "Rainfall", "Humidity", "School holiday"]
    corr = view[cols].corr().round(2)
    heat = go.Figure(go.Heatmap(z=corr.values, x=names, y=names, colorscale="RdBu_r", zmin=-1, zmax=1,
                                text=corr.values, texttemplate="%{text}"))
    heat.update_layout(height=420, title="Correlation heatmap", margin=dict(t=50))
    st.plotly_chart(heat, use_container_width=True)

# ---------------------------------------------------------------- tab 3: model performance
with tab3:
    test = df[df["split"] == "test"].copy()
    st.markdown("Model tested on **unseen weeks in 2018–2019** (trained on 2009–2017). Move the cut-off to see the trade-off.")
    cut = st.slider("Send an alert when risk is at least (%)", 5, 95, 50, step=5) / 100
    pred = (test["risk"] >= cut).astype(int)
    tp = int(((pred == 1) & (test["outbreak"] == 1)).sum())
    fp = int(((pred == 1) & (test["outbreak"] == 0)).sum())
    fn = int(((pred == 0) & (test["outbreak"] == 1)).sum())
    tn = int(((pred == 0) & (test["outbreak"] == 0)).sum())
    recall = tp / (tp + fn) if tp + fn else 0
    precision = tp / (tp + fp) if tp + fp else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Outbreak weeks caught (recall)", f"{recall * 100:.0f}%", f"{tp} of {tp + fn}", delta_color="off")
    m2.metric("Alerts that were real (precision)", f"{precision * 100:.0f}%", f"{tp} of {tp + fp}", delta_color="off")
    m3.metric("ROC-AUC (test)", "0.915")
    m4.metric("CV ROC-AUC (train)", "0.845")

    p, q = st.columns(2)
    with p:
        cm = go.Figure(go.Heatmap(z=[[tn, fp], [fn, tp]], x=["Predicted normal", "Predicted outbreak"],
                                  y=["Actual normal", "Actual outbreak"], colorscale="Blues", showscale=False,
                                  text=[[tn, fp], [fn, tp]], texttemplate="%{text}", textfont={"size": 22}))
        cm.update_layout(height=340, title="Confusion matrix", yaxis=dict(autorange="reversed"), margin=dict(t=50))
        st.plotly_chart(cm, use_container_width=True)
    with q:
        comp = pd.DataFrame({
            "Model": ["Logistic Regression (chosen)", "Random Forest"],
            "CV ROC-AUC": [0.845, 0.726], "Test ROC-AUC": [0.915, 0.735]})
        st.dataframe(comp, hide_index=True, use_container_width=True)
        base = (test["cases_lag1"] > test["threshold"]).astype(int)
        b_tp = int(((base == 1) & (test["outbreak"] == 1)).sum())
        b_rec = b_tp / max(int(test["outbreak"].sum()), 1)
        b_pre = b_tp / max(int(base.sum()), 1)
        st.markdown(
            f"**Simple rule for comparison** — 'outbreak if last week was already above the threshold': "
            f"recall {b_rec * 100:.0f}%, precision {b_pre * 100:.0f}%.  \n"
            "The rule gives fewer false alarms but can never warn about the **first week** of a wave. "
            "The model caught both wave starts the rule missed (March and July 2018)."
        )

# ---------------------------------------------------------------- tab 4: what-if (live prediction)
with tab4:
    st.markdown("Enter last week's situation and the model predicts the outbreak risk for **next week**.")
    w1, w2, w3 = st.columns(3)
    with w1:
        cases1 = st.number_input("Cases last week", 0, 1500, int(row["cases"]))
        cases2 = st.number_input("Cases two weeks ago", 0, 1500, int(view.iloc[i - 1]["cases"]) if i > 0 else int(row["cases"]))
    with w2:
        temp = st.slider("Average temperature, last 4 weeks (°C)", 24.0, 30.0, float(round(row["temp_mean"], 1)), 0.1)
        rain = st.slider("Rainfall per week, last 4 weeks (mm)", 0, 300, int(min(row["rain_mm"], 300)))
    with w3:
        hol_next = st.checkbox("Next week is a school holiday", value=False)
        hol_last = st.checkbox("Last week was a school holiday", value=bool(row["school_holiday"]))
        woy = st.slider("Week of year (next week)", 1, 52, int(min(row["week_ending"].isocalendar()[1] % 52 + 1, 52)))

    values = dict(zip(params["features"], params["median"]))
    values.update({"cases_lag1": cases1, "cases_lag2": cases2, "school_holiday": int(hol_next),
                   "holiday_lag1": int(hol_last), "week_of_year": woy})
    for k in range(1, 5):
        values[f"temp_lag{k}"] = temp
        values[f"rain_lag{k}"] = rain
    p_next = predict(params, values)
    lvl = level_of(p_next, amber_cut, red_cut)
    st.markdown(
        f"""<div style="border-left:8px solid {LEVEL_COLOUR[lvl]};padding:14px 18px;background:rgba(127,127,127,0.08);border-radius:6px">
        <span style="font-size:2em;font-weight:700;color:{LEVEL_COLOUR[lvl]}">{p_next * 100:.0f}% — {lvl}</span><br>
        {ACTIONS[lvl]}</div>""",
        unsafe_allow_html=True,
    )
    st.caption("Humidity is set to its typical value. Same Logistic Regression model as the notebook.")

# ---------------------------------------------------------------- tab 5: data
with tab5:
    show = view[["week_ending", "cases", "threshold", "outbreak", "risk", "level", "temp_mean", "rain_mm",
                 "rh_mean", "school_holiday", "cases_per_100k_children"]].copy()
    show["risk"] = (show["risk"] * 100).round(1)
    show = show.round({"threshold": 1, "temp_mean": 2, "rain_mm": 1, "rh_mean": 1, "cases_per_100k_children": 2})
    st.dataframe(show, hide_index=True, use_container_width=True, height=420)
    st.download_button("Download this table (CSV)", show.to_csv(index=False), "hfmd_weekly_risk.csv", "text/csv")
    st.caption("Sources: MOH Malaysia HFMD surveillance via PMC12180618 · Open-Meteo · MOE school calendar · DOSM.")
