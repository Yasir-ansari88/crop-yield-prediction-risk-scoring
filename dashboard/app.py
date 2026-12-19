import sys
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core

# Design system
PRIMARY = "#0F5C45"
ACCENT = "#1B7F5C"
MINT = "#7CC4A5"
INK = "#14231C"
MUTED = "#5B6B63"
LINE = "#E3EAE6"
AMBER = "#D99A00"
RED = "#C8453B"
BLUE = "#2F6FA3"
GREY = "#9AA5B1"
LEVEL_COLORS = {"Low": ACCENT, "Medium": AMBER, "High": RED, "Unknown": GREY}

st.set_page_config(
    page_title="Crop Yield Intelligence",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1240px;}

.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li, .stApp label,
.hero, .kpi, .card, .section, .note, .warn, .brand, .sidecard, .footer {
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}

/* ---------- hero banner ---------- */
.hero {background: linear-gradient(120deg, #0B4A37 0%, #1B7F5C 62%, #43A982 100%);
       border-radius: 22px; padding: 30px 36px 26px 36px; position: relative; overflow: hidden;
       box-shadow: 0 12px 32px rgba(15,92,69,.28); margin-bottom: 24px;}
.hero:after {content: ""; position: absolute; right: -70px; top: -70px; width: 280px; height: 280px;
             border-radius: 50%; background: rgba(255,255,255,.08);}
.hero:before {content: ""; position: absolute; right: 150px; bottom: -110px; width: 220px; height: 220px;
              border-radius: 50%; background: rgba(255,255,255,.06);}
.hero h1 {color: #ffffff !important; margin: 0; font-size: 2.25rem; font-weight: 800;
          letter-spacing: -0.02em; padding: 0;}
.hero p {color: rgba(255,255,255,.88) !important; margin: 6px 0 0 0; font-size: 1.05rem;}
.pill {display: inline-block; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28);
       color: #ffffff; padding: 3px 13px; border-radius: 999px; font-size: .78rem; margin: 14px 8px 0 0;
       font-weight: 500; position: relative; z-index: 1;}

/* ---------- KPI cards ---------- */
.kpi {background: #ffffff; border: 1px solid #E3EAE6; border-left: 5px solid var(--tone, #1B7F5C);
      border-radius: 14px; padding: 15px 18px; box-shadow: 0 2px 10px rgba(16,40,30,.05);
      transition: transform .15s ease, box-shadow .15s ease; margin-bottom: 8px; box-sizing: border-box;
      height: 130px; overflow: hidden;}   /* fixed height: every card in a row is exactly the same size */
.kpi:hover {transform: translateY(-2px); box-shadow: 0 10px 24px rgba(16,40,30,.11);}
.kpi .label {font-size: .72rem; text-transform: uppercase; letter-spacing: .07em; color: #5B6B63; font-weight: 600;}
.kpi .value {font-size: 1.75rem; font-weight: 800; color: #14231C; line-height: 1.2; margin-top: 4px;}
.kpi .sub {font-size: .82rem; color: #5B6B63; margin-top: 3px; line-height: 1.35;
          display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;}

/* ---------- feature cards ---------- */
.card {background: #ffffff; border: 1px solid #E3EAE6; border-radius: 16px; padding: 20px 22px;
       box-shadow: 0 2px 10px rgba(16,40,30,.05); min-height: 150px; box-sizing: border-box;}
.card .ico {font-size: 1.6rem; margin-bottom: 6px;}
.card .ttl {font-weight: 700; color: #14231C; font-size: 1.05rem; margin-bottom: 4px;}
.card .txt {color: #5B6B63; font-size: .92rem; line-height: 1.45;}

/* ---------- section titles ---------- */
.section {margin: 28px 0 4px 0; display: flex; align-items: center; gap: 10px;}
.section .bar {width: 6px; height: 24px; border-radius: 3px; background: linear-gradient(#1B7F5C, #43A982);}
.section .t {margin: 0; font-size: 1.3rem; font-weight: 700; color: #14231C;}
.section-sub {color: #5B6B63; font-size: .9rem; margin: 0 0 12px 16px;}

/* ---------- callouts ---------- */
.note {border-left: 4px solid #1B7F5C; background: rgba(27,127,92,.08); padding: 12px 16px;
       border-radius: 8px; margin: 10px 0; color: #14231C;}
.warn {border-left: 4px solid #D99A00; background: rgba(217,154,0,.10); padding: 12px 16px;
       border-radius: 8px; margin: 10px 0; color: #14231C;}

/* ---------- badges, meters, range bar ---------- */
.badge {display: inline-block; padding: 3px 14px; border-radius: 999px; color: #ffffff;
        font-weight: 700; font-size: .85rem; box-shadow: 0 2px 8px rgba(0,0,0,.15);}
.panel {background: #ffffff; border: 1px solid #E3EAE6; border-radius: 16px; padding: 18px 22px;
        box-shadow: 0 2px 10px rgba(16,40,30,.05); margin: 8px 0 14px 0;}
.panel .ptitle {font-size: .78rem; text-transform: uppercase; letter-spacing: .07em; color: #5B6B63;
                font-weight: 600; margin-bottom: 14px;}
.rbar {position: relative; height: 16px; background: #E8F3EC; border-radius: 8px; margin: 14px 0 6px 0;}
.rb80 {position: absolute; top: 0; height: 16px; background: #7CC4A5; border-radius: 8px;}
.rmark {position: absolute; top: -6px; width: 4px; height: 28px; background: #0F5C45; border-radius: 2px;
        transform: translateX(-2px);}
.rlabels {display: flex; justify-content: space-between; font-size: .8rem; color: #5B6B63;}
.legend {font-size: .8rem; color: #5B6B63; margin-top: 8px;}
.meter {height: 12px; background: #EEF2F0; border-radius: 6px; overflow: hidden; margin-top: 10px;}
.meter > div {height: 12px; border-radius: 6px;}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {background: linear-gradient(185deg, #0B4A37 0%, #0F5C45 100%);}
[data-testid="stSidebar"] * {color: #EAF4EE;}
[data-testid="stSidebar"] hr {border-color: rgba(255,255,255,.18);}
[data-testid="stSidebar"] [role="radiogroup"] label {padding: 8px 12px; border-radius: 10px; margin-bottom: 2px;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background: rgba(255,255,255,.10);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background: rgba(255,255,255,.18); font-weight: 700;}
.brand {display: flex; align-items: center; gap: 12px; padding: 6px 4px 14px 4px;}
.brand .logo {font-size: 2rem; background: rgba(255,255,255,.14); border-radius: 12px; padding: 4px 10px;}
.brand .name {font-weight: 800; font-size: 1.1rem; line-height: 1.15; color: #ffffff;}
.brand .tag {font-size: .74rem; opacity: .75;}
.sidecard {background: rgba(255,255,255,.09); border-radius: 12px; padding: 12px 14px; font-size: .82rem;
           line-height: 1.5; border: 1px solid rgba(255,255,255,.12);}

/* ---------- tabs, inputs, tables ---------- */
div[data-baseweb="tab-list"] {gap: 6px; border-bottom: 1px solid #E3EAE6;}
button[data-baseweb="tab"] {font-weight: 600; font-size: .95rem; padding: 10px 16px;}
button[data-baseweb="tab"][aria-selected="true"] {color: #0F5C45;}
div[data-baseweb="select"] > div {border-radius: 10px;}
[data-testid="stDataFrame"] {border: 1px solid #E3EAE6; border-radius: 12px; overflow: hidden;}
.stDownloadButton button {border-radius: 10px; font-weight: 600;}

.footer {text-align: center; color: #8A978F; font-size: .78rem; margin-top: 42px; padding-top: 14px;
         border-top: 1px solid #E3EAE6;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# UI helpers
def hero(title, subtitle, pills=()):
    pill_html = "".join(f'<span class="pill">{p}</span>' for p in pills)
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p>{pill_html}</div>',
        unsafe_allow_html=True,
    )


def section(title, subtitle=""):
    st.markdown(
        f'<div class="section"><div class="bar"></div><div class="t">{title}</div></div>'
        + (f'<div class="section-sub">{subtitle}</div>' if subtitle else ""),
        unsafe_allow_html=True,
    )


def kpi(label, value, sub="", icon="", tone=ACCENT):
    st.markdown(
        f'<div class="kpi" style="--tone:{tone}"><div class="label">{icon} {label}</div>'
        f'<div class="value">{value}</div><div class="sub" title="{sub}">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def feature_card(icon, title, text):
    st.markdown(
        f'<div class="card"><div class="ico">{icon}</div><div class="ttl">{title}</div>'
        f'<div class="txt">{text}</div></div>',
        unsafe_allow_html=True,
    )


def badge(level):
    color = LEVEL_COLORS.get(level, GREY)
    return f'<span class="badge" style="background:{color}">{level} risk</span>'


def note(text, warning=False):
    css = "warn" if warning else "note"
    st.markdown(f'<div class="{css}">{text}</div>', unsafe_allow_html=True)


def footer():
    st.markdown(
        '<div class="footer">Crop Yield Intelligence &nbsp;·&nbsp; Built with Streamlit &nbsp;·&nbsp; '
        'Ranges and risk scores are estimates, not guarantees</div>',
        unsafe_allow_html=True,
    )


def fmt(x, digits=2):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:,.{digits}f}"


def style(chart, height=320):
    """Consistent, clean look for every chart."""
    return (
        chart.properties(height=height)
        .configure_view(strokeWidth=0)
        .configure_axis(gridColor=LINE, domainColor="#C9D5CE", tickColor="#C9D5CE", labelColor=MUTED,
                        titleColor=MUTED, labelFontSize=12, titleFontSize=12, titleFontWeight="normal")
        .configure_legend(labelColor=MUTED, titleColor=MUTED)
    )


def show(chart, height=320):
    st.altair_chart(style(chart, height), theme=None)


def bar_chart(data, category, value, title, color=ACCENT, height=320):
    chart = (
        alt.Chart(data)
        .mark_bar(color=color, cornerRadiusEnd=4)
        .encode(
            x=alt.X(f"{value}:Q", title=title),
            y=alt.Y(f"{category}:N", sort="-x", title=None),
            tooltip=[category, alt.Tooltip(f"{value}:Q", format=",.2f")],
        )
    )
    show(chart, height)


def range_bar(lo90, lo80, pred, hi80, hi90):
    span = max(hi90 - lo90, 1e-9)

    def pos(v):
        return float(min(100.0, max(0.0, (v - lo90) / span * 100)))

    st.markdown(
        f'<div class="rbar"><div class="rb80" style="left:{pos(lo80):.1f}%;width:{pos(hi80) - pos(lo80):.1f}%"></div>'
        f'<div class="rmark" style="left:{pos(pred):.1f}%"></div></div>'
        f'<div class="rlabels"><span>{fmt(lo90)}</span><span>{fmt(hi90)}</span></div>'
        f'<div class="legend">Light band: 90% range &nbsp;·&nbsp; Dark band: 80% range &nbsp;·&nbsp; '
        f'Dark marker: predicted yield</div>',
        unsafe_allow_html=True,
    )


def risk_meter(score, level):
    color = LEVEL_COLORS.get(level, GREY)
    st.markdown(
        f'<div class="meter"><div style="width:{max(2.0, score * 100):.0f}%;background:{color}"></div></div>',
        unsafe_allow_html=True,
    )


def csv_bytes(frame):
    return frame.to_csv(index=False).encode("utf-8")


# Load everything once
@st.cache_resource(show_spinner="Loading data and models...")
def get_bundle():
    return core.build_bundle()


missing = core.missing_files()
if missing:
    hero("Crop Yield Intelligence", "Set-up needed before the dashboard can start")
    st.error("Some files created by the notebooks are missing.")
    st.markdown(" Missing files:")
    st.code("\n".join(missing))
    st.stop()

HELP_ENV = (
    "The notebooks and the dashboard must run in the **same Python environment**, because saved models only load "
    "with the same scikit-learn version.\n\n"
    "**Fix (recommended):** in the terminal, activate the project's virtual environment and run "
    "`pip install ipykernel`, then `python -m ipykernel install --user --name cropyield`. "
    "In Jupyter choose the kernel **cropyield**, re-run notebooks **05 to 08**, and restart the dashboard.\n\n"
    "**Alternative:** install the scikit-learn version the notebooks used: `pip install scikit-learn==<that version>`."
)

problem = core.environment_problem()
if problem:
    hero("Crop Yield Intelligence", "Environment check")
    st.error(problem)
    st.markdown(HELP_ENV)
    st.stop()

try:
    bundle = get_bundle()
except (AttributeError, ImportError, ModuleNotFoundError) as error:
    hero("Crop Yield Intelligence", "Models could not be loaded")
    st.error("A saved model could not be loaded. This usually means the notebooks and the dashboard use "
             "different library versions.")
    st.markdown(HELP_ENV)
    st.code(f"{type(error).__name__}: {error}")
    st.stop()

df = bundle["df"]
perf = bundle["perf"]
coverage = bundle["coverage"]
naive_row = perf[perf["Model"].str.startswith("Naive")].iloc[0]
final_row = perf[perf["Model"].str.startswith("Final")].iloc[0]
test_years = sorted(df.loc[bundle["is_test"], "Crop_Year"].unique())
YEARS = f"{int(df['Crop_Year'].min())}-{int(df['Crop_Year'].max())}"


# Page: Overview
def page_overview():
    hero("Crop Yield Intelligence",
         "Yield prediction, uncertainty ranges and low-yield risk for Indian crops",
         pills=[f"{YEARS}", f"{df['Crop'].nunique()} crops", f"{df['State'].nunique()} states",
                f"{len(df):,} records"])

    section("Model accuracy at a glance",
            f"Tested on {test_years[0]}-{test_years[-1]}, years the model never saw during training")
    gain = (1 - final_row["WAPE %"] / naive_row["WAPE %"]) * 100
    rel = bundle["reliability"]
    high = rel["Real_low_yield_rate"].get("High", np.nan)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Typical error (WAPE)", f"{final_row['WAPE %']:.1f}%", f"naive baseline: {naive_row['WAPE %']:.1f}%", "", ACCENT)
    with c2:
        kpi("Gain over last year", f"{gain:.1f}%", "lower error than repeating last year","", BLUE)
    with c3:
        kpi("80% range coverage", f"{coverage[80]:.0f}%", "real yields inside the range", "", ACCENT)
    with c4:
        kpi("High-risk hit rate", f"{high:.0f}%" if not np.isnan(high) else "n/a","of High-risk rows were really low-yield", "", RED)

    left, right = st.columns([3, 2])
    with left:
        section("Error compared with the baseline")
        chart_df = perf[["Model", "WAPE %"]].copy()
        chart = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusEnd=6, size=34)
            .encode(
                x=alt.X("WAPE %:Q", title="WAPE %", scale=alt.Scale(zero=True)),
                y=alt.Y("Model:N", sort=None, title=None),
                color=alt.Color("Model:N", legend=None,
                                scale=alt.Scale(domain=list(chart_df["Model"]),
                                                range=[GREY if m.startswith("Naive") else ACCENT if m.startswith("Final") else MINT
                                                       for m in chart_df["Model"]])),
                tooltip=["Model", alt.Tooltip("WAPE %:Q", format=".2f")],
            )
        )
        show(chart, 60 + 38 * len(chart_df))
    with right:
        section("Key message")
        note(f"Four models were trained and compared; <b>{bundle['model_name']}</b> had the lowest validation error "
             "and is used for every prediction. Last year's yield is already a strong forecast for this dataset, so the "
             "model improves on it only slightly. The <b>ranges</b> and <b>risk scores</b> are the most useful outputs.")

    section("What you can do here")
    a, b, c = st.columns(3)
    with a:
        feature_card("🔮", "Predict yield",
                     "Pick a crop, state, season and year to get an expected yield with an 80% and 90% range.")
    with b:
        feature_card("⚠️", "Spot low-yield risk",
                     "A watch list of crop-state-seasons likely to fall below 80% of their normal yield.")
    with c:
        feature_card("📊", "Explore patterns",
                     "Trends, seasons and stability of every crop, plus how the model compares with a simple baseline.")
    footer()


# Page: Yield Patterns
def page_patterns():
    hero("Yield Patterns", "Trends, seasons and stability across crops and states",
         pills=[f"{YEARS}", f"{df['Crop'].nunique()} crops"])

    crops = sorted(df["Crop"].unique())
    c1, c2 = st.columns(2)
    with c1:
        crop = st.selectbox("Crop", crops, index=crops.index("Rice") if "Rice" in crops else 0)
    crop_df = df[df["Crop"] == crop]
    states = ["All states"] + sorted(crop_df["State"].unique())
    with c2:
        state = st.selectbox("State", states)
    sub = crop_df if state == "All states" else crop_df[crop_df["State"] == state]
    where = "" if state == "All states" else f" in {state}"

    tab1, tab2, tab3 = st.tabs(["Trend", "Seasons and states", "Stability"])

    with tab1:
        section(f"Average yield over time: {crop}{where}")
        trend = sub.groupby("Crop_Year")["Yield"].mean().reset_index().rename(columns={"Crop_Year": "Year"})
        base = alt.Chart(trend).encode(
            x=alt.X("Year:O", title="Year"),
            y=alt.Y("Yield:Q", title="Average yield"),
            tooltip=["Year:O", alt.Tooltip("Yield:Q", format=",.2f")],
        )
        area = alt.Chart(trend).mark_area(color=ACCENT, opacity=0.12).encode(x="Year:O", y="Yield:Q")
        show(area + base.mark_line(color=ACCENT, strokeWidth=3) +
             base.mark_point(color=ACCENT, filled=True, size=70), 340)

    with tab2:
        left, right = st.columns(2)
        with left:
            section("By season")
            season = sub.groupby("Season")["Yield"].mean().reset_index()
            bar_chart(season, "Season", "Yield", "Average yield", height=260)
        with right:
            if state == "All states":
                section("Top states")
                by_state = crop_df.groupby("State")["Yield"].mean().nlargest(12).reset_index()
                bar_chart(by_state, "State", "Yield", "Average yield", height=260)
            else:
                section("Records per year")
                counts = sub.groupby("Crop_Year").size().reset_index(name="Records").rename(columns={"Crop_Year": "Year"})
                show(alt.Chart(counts).mark_bar(color=ACCENT, cornerRadiusEnd=4).encode(x="Year:O", y="Records:Q"), 260)

    with tab3:
        section("Which crops are the most stable?",
                "Variation = how much the national yearly average moves around its mean (lower = steadier). "
                "Crops with fewer than 10 years are left out.")
        yearly = df.groupby(["Crop", "Crop_Year"])["Yield"].mean().reset_index()
        stab = yearly.groupby("Crop")["Yield"].agg(Average="mean", Std="std", Years="count").reset_index()
        stab = stab[stab["Years"] >= 10]
        stab["Variation %"] = (stab["Std"] / stab["Average"] * 100).round(1)
        stab = stab.drop(columns="Std").sort_values("Variation %")
        stab["Average"] = stab["Average"].round(2)
        st.dataframe(
            stab, hide_index=True,
            column_config={"Variation %": st.column_config.ProgressColumn(
                "Variation %", min_value=0, max_value=float(max(stab["Variation %"].max(), 1)), format="%.1f")},
        )
    footer()

# Page: Predict Yield
def page_predict():
    hero("Predict Yield", "Expected yield with an uncertainty range and a low-yield risk score",
         pills=["Next-year forecast", "80% and 90% ranges"])

    options = core.series_options(df)
    crops = sorted(options["Crop"].unique())

    section("1. Choose the crop and the year")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        crop = st.selectbox("Crop", crops, index=crops.index("Rice") if "Rice" in crops else 0)
    states = sorted(options[options["Crop"] == crop]["State"].unique())
    with c2:
        state = st.selectbox("State", states)
    seasons = sorted(options[(options["Crop"] == crop) & (options["State"] == state)]["Season"].unique())
    with c3:
        season = st.selectbox("Season", seasons)

    series = df[(df["Crop"] == crop) & (df["State"] == state) & (df["Season"] == season)].sort_values("Crop_Year")
    last_row = series.iloc[-1]
    last_year = int(last_row["Crop_Year"])
    with c4:
        year = st.number_input("Year to predict", min_value=int(series["Crop_Year"].min()) + 1, max_value=2040, value=last_year + 1, step=1)

    key = f"{crop}|{state}|{season}"
    section("2. Field conditions", "Pre-filled with the latest values on record. Change them to explore.")
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        area = st.number_input("Area (hectares)", min_value=0.0, value=float(last_row["Area"]), key=f"area|{key}")
    with d2:
        rain = st.number_input("Annual rainfall (mm)", min_value=0.0, value=float(last_row["Annual_Rainfall"]),
                               key=f"rain|{key}")
    with d3:
        fert = st.number_input("Fertilizer (kg)", min_value=0.0, value=float(last_row["Fertilizer"]), key=f"fert|{key}")
    with d4:
        pest = st.number_input("Pesticide (kg)", min_value=0.0, value=float(last_row["Pesticide"]), key=f"pest|{key}")

    res = core.predict_one(bundle, crop, state, season, int(year), area, rain, fert, pest)
    lo80, hi80 = res["range"][80]
    lo90, hi90 = res["range"][90]

    section("3. Result", f"{crop} · {state} · {season} · {int(year)}")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi("Predicted yield", fmt(res["prediction"]), f"last year: {fmt(res['last_year'])}", "", ACCENT)
    with k2:
        kpi("80% range", f"{fmt(lo80)} - {fmt(hi80)}", f"90%: {fmt(lo90)} - {fmt(hi90)}", "", BLUE)
    with k3:
        kpi("Normal yield", fmt(res["normal"]),
            "median of 1997-2015" if res["normal"] is not None else "not enough history", "", GREY)
    with k4:
        if res["risk"] is None:
            kpi("Low-yield risk", "n/a", "needs 5+ years of history", "", GREY)
        else:
            real = bundle["reliability"]["Real_low_yield_rate"].get(res["risk_level"], np.nan)
            sub = f"{res['risk_level']} group: {real:.0f}% were really low-yield" if not np.isnan(real) else ""
            kpi("Low-yield risk", f"{res['risk'] * 100:.0f}%", sub, "", LEVEL_COLORS.get(res["risk_level"], GREY))

    st.markdown('<div class="panel"><div class="ptitle">Where the prediction sits inside its range</div>',
                unsafe_allow_html=True)
    range_bar(lo90, lo80, res["prediction"], hi80, hi90)
    if res["risk"] is not None:
        st.markdown(f'<div class="ptitle" style="margin-top:18px">Low-yield risk &nbsp; {badge(res["risk_level"])}</div>',
                    unsafe_allow_html=True)
        risk_meter(res["risk"], res["risk_level"])
    st.markdown("</div>", unsafe_allow_html=True)

    if res["n_history"] == 0:
        note("There are no earlier years for this combination, so this prediction is only a rough guess.", warning=True)
    elif int(year) > last_year + 1:
        note(f"You are predicting {int(year) - last_year} years past the last record ({last_year}). "
             "The range was calibrated for next-year predictions, so treat it as optimistic.", warning=True)
    if res["actual"] is not None:
        note(f"The real recorded yield for {int(year)} is <b>{fmt(res['actual'])}</b>.")

    tab1, tab2 = st.tabs(["History and prediction", "How it was made"])
    with tab1:
        hist = res["history"].copy()
        point = pd.DataFrame({"Year": [int(year)], "Predicted": [res["prediction"]], "Lower": [lo80], "Upper": [hi80]})
        line = alt.Chart(hist).mark_line(color=GREY, point=alt.OverlayMarkDef(color=GREY, size=45), strokeWidth=2.5).encode(
            x=alt.X("Year:O", title="Year"), y=alt.Y("Yield:Q", title="Yield"),
            tooltip=["Year:O", alt.Tooltip("Yield:Q", format=",.2f")])
        band = alt.Chart(point).mark_rule(color=ACCENT, size=10, opacity=0.35).encode(
            x="Year:O", y="Lower:Q", y2="Upper:Q")
        dot = alt.Chart(point).mark_point(color=ACCENT, filled=True, size=190).encode(
            x="Year:O", y="Predicted:Q", tooltip=["Year:O", alt.Tooltip("Predicted:Q", format=",.2f")])
        layers = line + band + dot
        if res["normal"] is not None:
            layers = layers + alt.Chart(pd.DataFrame({"y": [res["threshold"]]})).mark_rule(
                color=RED, strokeDash=[6, 4]).encode(y="y:Q")
        show(layers, 330)
        if res["normal"] is not None:
            st.caption(f"Red dashed line: the low-yield threshold ({fmt(res['threshold'])}, which is 80% of the normal yield). "
                       "Green bar: 80% range. Grey line: recorded yields.")

        export = pd.DataFrame([{
            "Crop": crop, "State": state, "Season": season, "Year": int(year),
            "Predicted yield": round(res["prediction"], 3),
            "Lower 80%": round(lo80, 3), "Upper 80%": round(hi80, 3),
            "Lower 90%": round(lo90, 3), "Upper 90%": round(hi90, 3),
            "Risk score %": None if res["risk"] is None else round(res["risk"] * 100, 1),
            "Risk level": res["risk_level"],
        }])
        st.download_button("Download this prediction (CSV)", csv_bytes(export),
                           file_name=f"prediction_{crop}_{state}_{int(year)}.csv", mime="text/csv")

    with tab2:
        st.markdown(
            f"- The model looks at this crop-state-season's earlier years (**{res['n_history']}** available), "
            "the area, rainfall, fertilizer and pesticide, and predicts the **change from last year's yield**.\n"
            f"- The prediction comes from the best of four trained models (**{bundle['model_name']}**). "
            + (f"Only part of its predicted change is used (weight **{bundle['weight']:.2f}**), because the weight was chosen "
               "on validation years and last year's yield is already a strong guess.\n"
               if bundle["weight"] < 0.995 else
               "Its predicted change is used in full (weight **1.00**): on the validation years, shrinking it did not help.\n")
            +
            "- The 80% range comes from how wrong the model was in 2013-2015: about 8 in 10 real yields should land inside it.\n"
            "- The risk score compares the prediction with the low-yield threshold, using the same past errors."
        )
    footer()

# Page: Low-Yield Risk
def page_risk():
    hero("Low-Yield Risk", "Crop-state-seasons where a yield below 80% of normal is likely",
         pills=["Watch list", "Low yield = below 80% of normal"])

    t = bundle["test_df"]
    years = sorted(y for y, n in t.groupby("Crop_Year").size().items() if n >= 100)
    if not years:
        st.warning("No out-of-sample years with enough rows were found.")
        return

    c1, c2, c3 = st.columns([1, 2, 2])
    with c1:
        year = st.selectbox("Year", years, index=len(years) - 1)
    yt = t[t["Crop_Year"] == year]
    with c2:
        crops = st.multiselect("Crops", sorted(yt["Crop"].unique()))
    with c3:
        states = st.multiselect("States", sorted(yt["State"].unique()))
    min_risk = st.slider("Show rows with a risk score of at least (%)", 0, 100, 50, step=5)

    view = yt
    if crops:
        view = view[view["Crop"].isin(crops)]
    if states:
        view = view[view["State"].isin(states)]
    flagged = view[view["Risk"] * 100 >= min_risk]

    k1, k2, k3 = st.columns(3)
    with k1:
        kpi("Rows scored", f"{len(view):,}", f"year {year}", "", BLUE)
    with k2:
        kpi("Rows flagged", f"{len(flagged):,}", f"risk score of {min_risk}% or more", "", AMBER)
    with k3:
        kpi("Really low-yield", f"{int(flagged['Low'].sum()):,}", "of the flagged rows (real data)", "", RED)

    tab1, tab2, tab3 = st.tabs(["Watch list", "Crops and states", "Can it be trusted?"])

    with tab1:
        table = flagged.sort_values("Risk", ascending=False).copy()
        table["Risk %"] = (table["Risk"] * 100).round(1)
        table = table[["Crop", "State", "Season", "Normal", "Predicted", "Yield", "Risk %", "Risk level"]]
        table = table.rename(columns={"Yield": "Actual yield"}).round(2)
        st.dataframe(
            table, hide_index=True,
            column_config={"Risk %": st.column_config.ProgressColumn("Risk %", min_value=0, max_value=100, format="%.0f%%")},
        )
        st.download_button("Download watch list (CSV)", csv_bytes(table),
                           file_name=f"watch_list_{year}.csv", mime="text/csv")

    with tab2:
        left, right = st.columns(2)
        with left:
            section("Riskiest crops")
            by_crop = view.groupby("Crop").agg(Rows=("Risk", "size"), Risk=("Risk", "mean")).reset_index()
            by_crop = by_crop[by_crop["Rows"] >= 5]
            by_crop["Average risk %"] = (by_crop["Risk"] * 100).round(1)
            bar_chart(by_crop.nlargest(10, "Average risk %"), "Crop", "Average risk %", "Average risk %", color=RED)
        with right:
            section("Riskiest states")
            by_state = view.groupby("State").agg(Rows=("Risk", "size"), Risk=("Risk", "mean")).reset_index()
            by_state = by_state[by_state["Rows"] >= 5]
            by_state["Average risk %"] = (by_state["Risk"] * 100).round(1)
            bar_chart(by_state.nlargest(10, "Average risk %"), "State", "Average risk %", "Average risk %", color=RED)

    with tab3:
        section("Do the risk levels match reality?",
                f"Checked on all out-of-sample years ({test_years[0]}-{test_years[-1]})")
        rel = bundle["reliability"].reset_index().rename(columns={
            "Risk level": "Level", "Average_score": "Average score %", "Real_low_yield_rate": "Really low-yield %"})
        st.dataframe(rel, hide_index=True)
        note("Quote the <b>Really low-yield %</b> column to clients. The score tends to overstate risk at the "
             "top end, because yields usually bounce back toward normal.")
    footer()

# Page: Model Performance
def page_performance():
    hero("Model Performance", "How accurate the model is, and compared with what",
         pills=[f"Tested on {test_years[0]}-{test_years[-1]}", f"Best model: {bundle['model_name']}",
                "Compared with a naive baseline"])

    tab1, tab2, tab3, tab4 = st.tabs(["Accuracy", "Predicted vs actual", "Drivers", "Ranges"])

    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1:
            kpi("MAE", f"{final_row['MAE']:.3f}", f"naive: {naive_row['MAE']:.3f}", "", ACCENT)
        with c2:
            kpi("RMSE", f"{final_row['RMSE']:.2f}", f"naive: {naive_row['RMSE']:.2f}", "", BLUE)
        with c3:
            kpi("Median % error", f"{final_row['Median % error']:.1f}%", f"naive: {naive_row['Median % error']:.1f}%", "", AMBER)
        section("Full comparison")
        shown = perf.copy()
        for col in ["R2", "RMSE", "MAE", "WAPE %", "Median % error"]:
            shown[col] = shown[col].round(3 if col in ("R2", "MAE") else 2)
        st.dataframe(shown, hide_index=True)
        note("<b>How to read this:</b> the naive baseline simply repeats last year's yield. A model is only useful if it "
             "beats it. The four trained models are shown on their own; the best one was chosen on <b>validation years</b>, "
             f"not on these test years. The final model is <b>{bundle['model_name']}</b>. Here every model is close to the "
             "baseline, so the gain is small.")

    with tab2:
        section("Predicted vs actual", "Both axes use a log scale. Points near the dashed line are accurate predictions.")
        sample = df[bundle["is_test"] & (df["Yield"] > 0) & (df["Predicted"] > 0)]
        sample = sample.sample(min(1800, len(sample)), random_state=1)[["Yield", "Predicted"]]
        sample = sample.rename(columns={"Yield": "Actual"})
        top = float(max(sample["Actual"].max(), sample["Predicted"].max()))
        low = float(min(sample["Actual"].min(), sample["Predicted"].min()))
        pts = alt.Chart(sample).mark_circle(color=ACCENT, opacity=0.35, size=30).encode(
            x=alt.X("Actual:Q", scale=alt.Scale(type="log")),
            y=alt.Y("Predicted:Q", scale=alt.Scale(type="log")),
            tooltip=[alt.Tooltip("Actual:Q", format=",.2f"), alt.Tooltip("Predicted:Q", format=",.2f")])
        diag = alt.Chart(pd.DataFrame({"a": [low, top], "b": [low, top]})).mark_line(
            color=RED, strokeDash=[5, 4]).encode(x="a:Q", y="b:Q")
        show(pts + diag, 420)

    with tab3:
        section("What drives the model?")
        imp = bundle["importance"].head(10).reset_index()
        imp.columns = ["Factor", "Importance"]
        imp["Importance"] = (imp["Importance"] * 100).round(1)
        bar_chart(imp, "Factor", "Importance", "Importance (%)", height=360)
        top3 = bundle["importance"].head(3)
        text = ", ".join(f"{name} ({value * 100:.0f}%)" for name, value in top3.items())
        st.caption(f"Largest factors: {text}. Importance is how much the error grows when a factor is shuffled. "
                   "The model predicts the change from last year's yield, so these scores show what explains "
                   "year-to-year changes.")

    with tab4:
        section("Do the prediction ranges hold up?", "Share of real yields that fell inside the range on the test years")
        c1, c2 = st.columns(2)
        with c1:
            kpi("80% range", f"{coverage[80]:.1f}%", "of real yields fell inside (target 80%)", "", ACCENT)
        with c2:
            kpi("90% range", f"{coverage[90]:.1f}%", "of real yields fell inside (target 90%)", "", BLUE)
    footer()

# Page: About
def page_about():
    hero("About", "Data, method and limits", pills=["Documentation"])
    tab1, tab2, tab3 = st.tabs(["Data", "Method", "Limits"])
    with tab1:
        st.markdown(
            f"- Yearly crop statistics for **{df['State'].nunique()} states** and **{df['Crop'].nunique()} crops**, "
            f"{YEARS}: area, production, yield, annual rainfall, fertilizer and pesticide.\n"
            "- Coconut is excluded because its yield is measured in nuts, not tonnes, and would distort every number.\n"
            "- `Production` is never used as an input, because yield is production divided by area "
            "(that would leak the answer)."
        )
    with tab2:
        st.markdown(
            "1. **Features:** earlier yields of the same crop, state and season (last year, two years ago, averages, "
            "trend), area, rainfall, fertilizer, pesticide.\n"
            "2. **Models:** four models (Random Forest, Gradient Boosting, XGBoost and SVM), each tuned with time-based "
            f"cross-validation. The one with the lowest validation error (**{bundle['model_name']}**) is used for predictions.\n"
            "3. **Final prediction:** last year's yield adjusted by the model's predicted change"
            + (f", scaled by a weight of {bundle['weight']:.2f}" if bundle["weight"] < 0.995 else "")
            + ". The weight was chosen on validation years, not on the test years.\n"
            "4. **Ranges:** built from the model's past errors (conformal prediction) and checked on the test years.\n"
            "5. **Risk:** chance that the yield falls below 80% of the crop-state-season's normal."
        )
    with tab3:
        note("The model is only slightly better than repeating last year's yield. The data has no soil, temperature or "
             "satellite information, and state-level weather was tested and gave no gain. District-level data and "
             "crop-specific weather would be the next step.", warning=True)
        st.markdown(
            "- Ranges are fairly wide because year-to-year changes are hard to predict from this data.\n"
            "- Some crops (for example Onion, Sweet potato, Sunflower) are covered less reliably by the ranges.\n"
            "- Risk scores are best used as a ranking; use the real rates in the reliability table when quoting numbers.\n"
            "- Predictions far beyond the last record are less reliable."
        )
    footer()


# Navigation
PAGES = {
    "Overview": page_overview,
    "Yield Patterns": page_patterns,
    "Predict Yield": page_predict,
    "Low-Yield Risk": page_risk,
    "Model Performance": page_performance,
    "About": page_about,
}

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="logo">🌾</div><div><div class="name">Crop Yield<br>Intelligence</div>'
        '<div class="tag">Forecasts · Ranges · Risk</div></div></div>',
        unsafe_allow_html=True,
    )
    choice = st.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed")
    st.divider()
    st.markdown(
        f'<div class="sidecard"><b>Data</b><br>{YEARS} · {df["Crop"].nunique()} crops · '
        f'{df["State"].nunique()} states<br><br><b>Validation</b><br>Trained up to {bundle["art"]["train_end"]}, '
        f'tested on {test_years[0]}-{test_years[-1]}</div>',
        unsafe_allow_html=True,
    )

PAGES[choice]()