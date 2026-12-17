"""
HFMD Early Warning Dashboard - BIT34503 Data Science, Section 3 Group 9 (UTHM)
SDG 3: Good Health and Well-being

Files needed in the same GitHub folder:
  app.py, requirements.txt, hfmd_dashboard_data.csv, model_params.json
"""
import base64
import json
import linecache
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

linecache.checkcache()  # drop stale source lines after an edit, so st.cache_data can read this file
st.set_page_config(page_title="HFMD Early Warning | SDG 3", page_icon="🩺", layout="wide")

GREEN, AMBER, RED, BLUE = "#2E8B57", "#D99A0B", "#C8413B", "#0F6E6A"
INK, MUTED, GRID, RAIN = "#16302B", "#3E5550", "#C5D3CF", "#3A7CA5"


def style(fig, height, title=None):
    """One look for every chart: same font, quiet grid, transparent background."""
    fig.update_layout(
        height=height, title=dict(text=title, x=0, xanchor="left", font=dict(size=20, color=INK)) if title else None,
        font=dict(family="Public Sans, sans-serif", size=16, color=INK),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=60 if title else 16, b=10),
        hoverlabel=dict(bgcolor="white", font=dict(family="Public Sans, sans-serif", size=17, color=INK)),
        legend=dict(orientation="h", y=-0.2, x=0, font=dict(color=INK, size=17), itemwidth=40),
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=MUTED, linewidth=1.5, zeroline=False, tickfont=dict(size=16, color=INK),
                     title_font=dict(size=17, color=INK))
    fig.update_yaxes(gridcolor=GRID, linecolor=MUTED, linewidth=1.5, zeroline=False, tickfont=dict(size=16, color=INK),
                     title_font=dict(size=17, color=INK))
    return fig


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, button, input, select, textarea {
  font-family: 'Public Sans', sans-serif;
}
.block-container { padding-top: 3.6rem; max-width: 1400px; }
.stMarkdown p, .stMarkdown li, [data-testid="stCaptionContainer"], .stAlert p { font-size: 1.08rem; line-height: 1.6; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: #3E5550 !important; }
label p, [data-testid="stWidgetLabel"] p { font-size: 1.02rem !important; }
h1, h2, h3 { letter-spacing: -0.02em; color: #16302B; }

/* sidebar */
[data-testid="stSidebar"] { background: #16302B; }
[data-testid="stSidebar"] * { color: #E3EEEB; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *,
[data-testid="stSidebar"] small { color: #F1F7F5 !important; font-size: 1rem; opacity: 1 !important; }
[data-testid="stSidebar"] [data-testid="stSliderTickBarMin"],
[data-testid="stSidebar"] [data-testid="stSliderTickBarMax"],
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"],
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] * { color: #FFFFFF !important; font-size: 0.95rem; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15); }
/* dropdown list: white list, dark text, bright mint highlight */
[data-testid="stSelectboxVirtualDropdown"] { background: #FFFFFF !important; border: 2px solid #5FE0C8 !important; }
[data-testid="stSelectboxVirtualDropdown"] [role="option"] { color: #16302B !important; font-size: 1rem; }
[data-testid="stSelectboxVirtualDropdown"] [role="option"] * { color: #16302B !important; }
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] { background: #C6F4EA !important; font-weight: 700; }
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"] { background: #5FE0C8 !important; font-weight: 700; }
/* sidebar sliders: brighter, bigger thumbs */
[data-testid="stSidebar"] [data-testid="stSlider"] [data-orientation="horizontal"]:not([role]) > div:first-child {
  height: 6px !important; background-color: rgba(255,255,255,0.45) !important; border-radius: 3px; }
[data-testid="stSidebar"] [data-testid="stSlider"] [role="group"] [data-rac]:not([data-orientation]) {
  width: 20px !important; height: 20px !important; background: #FFFFFF !important;
  border: 3px solid #5FE0C8; box-shadow: 0 0 0 3px rgba(95,224,200,0.25); }
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role] { background: #FFFFFF; }
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role] *,
[data-testid="stSidebar"] [data-testid="stSelectbox"] input { color: #16302B !important; -webkit-text-fill-color: #16302B; }

/* KPI cards */
[data-testid="stMetric"] {
  background: #FFFFFF; border: 1px solid #DCE5E2; border-radius: 10px;
  padding: 14px 18px 12px; min-height: 118px; box-sizing: border-box;
}
[data-testid="stMetricLabel"] p { font-size: 1rem; color: #3E5550; font-weight: 500; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { font-family: 'Public Sans', sans-serif !important; }
[data-testid="stMetricValue"] { font-weight: 700; color: #16302B; font-variant-numeric: tabular-nums;
  font-size: clamp(1.4rem, 2.2vw, 2.1rem); }
[data-testid="stMetricLabel"] p, [data-testid="stMetricDelta"] div { white-space: normal !important; overflow: visible !important; }

/* tabs */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #DCE5E2; }
.stTabs [data-baseweb="tab"] { padding: 10px 16px; font-weight: 600; font-size: 1.05rem; color: #3E5550; }
.stTabs [aria-selected="true"] { color: #0F6E6A; }

/* hero */
.hero { display: grid; grid-template-columns: minmax(260px, 1fr) 2fr; border-radius: 12px; overflow: hidden;
        border: 1px solid #DCE5E2; background: #FFFFFF; margin: 6px 0 18px; }
.hero-level { padding: 22px 24px; color: #FFFFFF; }
.hero-level .lvl { font-size: 1.15rem; font-weight: 600; opacity: 0.9; }
.hero-level .pct { font-size: 3.6rem; font-weight: 800; line-height: 1; margin: 6px 0 4px;
                   font-variant-numeric: tabular-nums; letter-spacing: -0.03em; }
.hero-level .wk { font-size: 1rem; opacity: 0.92; }
.hero-body { padding: 22px 26px; }
.hero-body .act { font-size: 1.3rem; font-weight: 600; color: #16302B; line-height: 1.45; max-width: 62ch; }
.hero-body .note { margin-top: 10px; color: #3E5550; font-size: 1.05rem; line-height: 1.5; max-width: 70ch; }
@media (max-width: 760px) { .hero { grid-template-columns: 1fr; } }

.masthead { position: relative; border-radius: 14px; overflow: hidden; min-height: 230px;
            background-color: #16302B; background-repeat: no-repeat;
            background-size: cover, auto 100%; background-position: center, right center;
            display: flex; align-items: center; padding: 34px 38px; margin-bottom: 18px; }
.masthead .mh-text { max-width: 560px; }
.masthead h1 { color: #FFFFFF !important; font-size: 2.7rem; font-weight: 800; line-height: 1.08;
               margin: 0 0 12px; padding: 0; letter-spacing: -0.025em; }
.masthead .subtitle { color: rgba(255,255,255,0.92); margin: 0; line-height: 1.55; font-size: 1.1rem; }
.mh-credit { position: absolute; right: 14px; bottom: 10px; font-size: 0.74rem; color: #16302B;
             background: rgba(255,255,255,0.78); padding: 2px 8px; border-radius: 999px; }
@media (max-width: 760px) { .masthead { padding: 24px 22px; min-height: 200px; }
  .masthead h1 { font-size: 2rem; } }
.tally span { display: inline-block; padding: 6px 14px; border-radius: 999px; font-size: 1.05rem;
              font-weight: 600; margin: 2px 4px 2px 0; }
</style>
""",
    unsafe_allow_html=True,
)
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
@st.cache_data
def image_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


st.markdown(
    f"""<div class="masthead" role="img"
         aria-label="A young child's palms with the red spots typical of hand, foot and mouth disease"
         style="background-image: linear-gradient(90deg, rgba(22,48,43,1) 0%, rgba(22,48,43,1) 44%,
                rgba(22,48,43,0.55) 62%, rgba(22,48,43,0.08) 85%, rgba(22,48,43,0) 100%),
                url('data:image/png;base64,{image_b64('assets/hfmd_hands.png')}');">
      <div class="mh-text">
        <h1>HFMD outbreak early warning</h1>
        <p class="subtitle">Weekly hand, foot and mouth disease risk for children under 5 in southern Malaysia.
        SDG 3: Good health and well-being. BIT34503 Data Science, Section 3, Group 9, UTHM.</p>
      </div>
      <span class="mh-credit">Red spots on the palms, a typical sign of HFMD</span>
    </div>""",
    unsafe_allow_html=True,
)

colour = LEVEL_COLOUR[row["level"]]
outcome = "an outbreak week" if row["outbreak"] == 1 else "a normal week"
holiday_txt = "It was a school holiday week." if row["school_holiday"] == 1 else "It was a school week."
st.markdown(
    f"""<div class="hero">
      <div class="hero-level" style="background:{colour}">
        <div class="lvl">{row['level'].title()} alert</div>
        <div class="pct">{row['risk'] * 100:.0f}%</div>
        <div class="wk">Outbreak risk, week ending {row['week_ending']:%d %b %Y}</div>
      </div>
      <div class="hero-body">
        <div class="act">{ACTIONS[row['level']]}</div>
        <div class="note">The forecast uses data up to the previous week. What actually happened:
        {int(row['cases'])} cases, {outcome}. {holiday_txt}</div>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

prev_cases = view.iloc[i - 1]["cases"] if i > 0 else None
delta = None if prev_cases is None else f"{row['cases'] - prev_cases:+.0f} vs prior week"
c1, c2, c3, c4 = st.columns(4)
c1.metric("Cases this week", f"{int(row['cases'])}", delta, delta_color="inverse")
c2.metric("Outbreak threshold", f"{row['threshold']:.0f} cases", "52-week mean + 2 SD", delta_color="off")
c3.metric("Cases per 100k children (0–4)", f"{row['cases_per_100k_children']:.1f}")
c4.metric("Model risk this week", f"{row['risk'] * 100:.0f}%", row["level"].title(), delta_color="off")
st.write("")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Fever chart", "What drives HFMD", "Model performance", "What-if simulator", "Data"]
)

# ---------------------------------------------------------------- tab 1: descriptive + predictive
with tab1:
    left, right = st.columns([2.5, 1.5])
    with left:
        fig = go.Figure()
        for _, h in view[view["school_holiday"] == 1].iterrows():
            fig.add_vrect(x0=h["week_ending"] - pd.Timedelta(days=6), x1=h["week_ending"],
                          fillcolor="#F2C230", opacity=0.4, line_width=0, layer="below")
        fig.add_trace(go.Scatter(x=view["week_ending"], y=view["cases"], name="Weekly cases",
                                 line=dict(color=BLUE, width=3), fill="tozeroy",
                                 fillcolor="rgba(15,110,106,0.08)"))
        fig.add_trace(go.Scatter(x=view["week_ending"], y=view["threshold"], name="Outbreak threshold",
                                 line=dict(color=RED, dash="dash", width=3)))
        ob = view[view["outbreak"] == 1]
        fig.add_trace(go.Scatter(x=ob["week_ending"], y=ob["cases"], mode="markers", name="Outbreak week",
                                 marker=dict(color=RED, size=11, line=dict(color="white", width=1.5))))
        fig.add_vline(x=row["week_ending"], line_color=INK, line_width=2, line_dash="dash")
        style(fig, 520, "Weekly cases vs outbreak threshold<br><span style='font-size:16px;color:#3E5550'>Yellow bands are school holidays</span>")
        fig.update_layout(hovermode="x unified")
        fig.update_yaxes(title_text="Cases per week", title_font=dict(size=17, color=INK))
        st.plotly_chart(fig, width="stretch")
    with right:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=row["risk"] * 100,
            number={"suffix": "%", "font": {"size": 46, "color": colour}},
            title={"text": f"Outbreak risk<br><span style='font-size:0.8em;color:{MUTED}'>{row['week_ending']:%d %b %Y}</span>",
                   "font": {"size": 20, "color": INK}},
            gauge={"axis": {"range": [0, 100], "tickcolor": INK, "tickfont": {"size": 16, "color": INK}},
                   "bar": {"color": INK, "thickness": 0.25},
                   "bgcolor": "white", "borderwidth": 0,
                   "steps": [{"range": [0, amber_pct], "color": "rgba(46,139,87,0.65)"},
                             {"range": [amber_pct, red_pct], "color": "rgba(217,154,11,0.70)"},
                             {"range": [red_pct, 100], "color": "rgba(200,65,59,0.75)"}]}))
        style(gauge, 340)
        gauge.update_layout(margin=dict(l=40, r=40, t=90, b=8))
        st.plotly_chart(gauge, width="stretch")
        counts = view["level"].value_counts()
        st.markdown(
            f"<b>Alerts in {years[0]}–{years[1]}</b><div class='tally'>"
            f"<span style='background:rgba(46,139,87,0.14);color:{GREEN}'>{counts.get('GREEN', 0)} green</span>"
            f"<span style='background:rgba(217,154,11,0.16);color:#A97400'>{counts.get('AMBER', 0)} amber</span>"
            f"<span style='background:rgba(200,65,59,0.14);color:{RED}'>{counts.get('RED', 0)} red</span></div>",
            unsafe_allow_html=True,
        )

    risk_fig = go.Figure(go.Bar(x=view["week_ending"], y=view["risk"] * 100,
                                marker_color=[LEVEL_COLOUR[l] for l in view["level"]], name="Risk",
                                marker_line_width=0))
    style(risk_fig, 320, "Weekly outbreak risk (%)")
    risk_fig.update_layout(yaxis=dict(range=[0, 100]), bargap=0.05)
    st.plotly_chart(risk_fig, width="stretch")

# ---------------------------------------------------------------- tab 2: diagnostic
with tab2:
    a, b = st.columns(2)
    with a:
        school = view.loc[view["school_holiday"] == 0, "cases"].mean()
        holiday = view.loc[view["school_holiday"] == 1, "cases"].mean()
        bar = go.Figure(go.Bar(x=["School weeks", "Holiday weeks"], y=[school, holiday],
                               marker_color=[BLUE, AMBER], marker_line_width=0, width=0.55, text=[f"{school:.1f}", f"{holiday:.1f}"],
                               textposition="outside"))
        style(bar, 440, "Average cases per week")
        bar.update_traces(textfont=dict(size=20, color=INK))
        bar.update_layout(showlegend=False)
        bar.update_yaxes(title_text="Cases", title_font=dict(size=17, color=INK))
        st.plotly_chart(bar, width="stretch")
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
        for name, col in [("Temperature", RED), ("Rainfall", RAIN), ("Humidity", GREEN)]:
            lf.add_trace(go.Scatter(x=lag_df["Lag (weeks)"], y=lag_df[name], name=name, mode="lines+markers",
                                    line=dict(color=col, width=4), marker=dict(size=12)))
        lf.add_hline(y=0, line_color=MUTED, line_width=1)
        style(lf, 440, "How weather k weeks earlier relates to cases")
        lf.update_xaxes(title_text="Weeks earlier", title_font=dict(size=17, color=INK))
        lf.update_yaxes(title_text="Correlation (r)", title_font=dict(size=17, color=INK))
        st.plotly_chart(lf, width="stretch")
        st.caption("Temperature has a weak positive link; rainfall and humidity have almost none.")

    cols = ["cases", "temp_mean", "rain_mm", "rh_mean", "school_holiday"]
    names = ["Cases", "Temperature", "Rainfall", "Humidity", "School holiday"]
    corr = view[cols].corr().round(2)
    heat = go.Figure(go.Heatmap(z=corr.values, x=names, y=names, colorscale=[[0, RAIN], [0.5, "#F7F9F8"], [1, RED]], zmin=-1, zmax=1, xgap=2, ygap=2,
                                text=corr.values, texttemplate="%{text}"))
    style(heat, 500, "Correlation heatmap")
    heat.update_traces(textfont=dict(size=18))
    st.plotly_chart(heat, width="stretch")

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
                                  y=["Actual normal", "Actual outbreak"], colorscale=[[0, "#E6EEEC"], [1, BLUE]], showscale=False, xgap=3, ygap=3,
                                  text=[[tn, fp], [fn, tp]], texttemplate="%{text}", textfont={"size": 30}))
        style(cm, 400, "Confusion matrix")
        cm.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(cm, width="stretch")
    with q:
        comp = pd.DataFrame({
            "Model": ["Logistic Regression (chosen)", "Random Forest"],
            "CV ROC-AUC": [0.845, 0.726], "Test ROC-AUC": [0.915, 0.735]})
        st.dataframe(comp, hide_index=True, width="stretch")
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
        f"""<div style="border-left:8px solid {LEVEL_COLOUR[lvl]};padding:16px 20px;background:#FFFFFF;border:1px solid #DCE5E2;border-left:8px solid {LEVEL_COLOUR[lvl]};border-radius:10px;margin-top:8px">
        <span style="font-size:2em;font-weight:700;color:{LEVEL_COLOUR[lvl]}">{p_next * 100:.0f}%</span> <span style="font-weight:600;color:{LEVEL_COLOUR[lvl]}">{lvl.title()} alert for next week</span><br>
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
    st.dataframe(show, hide_index=True, width="stretch", height=420)
    st.download_button("Download this table (CSV)", show.to_csv(index=False), "hfmd_weekly_risk.csv", "text/csv")
    st.caption("Sources: MOH Malaysia HFMD surveillance via PMC12180618 · Open-Meteo · MOE school calendar · DOSM.")
