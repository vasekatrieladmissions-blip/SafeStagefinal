# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║              SafeStage Analytics Dashboard  —  app.py                      ║
# ║   Next-Gen Anti-Scalper Ticketing  |  Purple & Teal Theme                  ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="SafeStage Analytics",
    page_icon="🎟️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
#  THEME  —  Purple (#9b59b6)  &  Teal (#1abc9c)
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
.stApp                           { background-color:#0d0d1a; color:#e0e0f0; }
[data-testid="stSidebar"]        { background:linear-gradient(180deg,#1a0a2e 0%,#0d1f2d 100%); }
[data-testid="stSidebar"] *      { color:#c8c8e8 !important; }
[data-testid="stSidebar"] hr     { border-color:#2e1a4e !important; }
h1 { background:linear-gradient(90deg,#9b59b6,#1abc9c);
     -webkit-background-clip:text; -webkit-text-fill-color:transparent;
     font-weight:800; font-size:2.1rem; margin-bottom:0; }
h2 { color:#1abc9c; font-weight:700; border-bottom:2px solid #9b59b6; padding-bottom:6px; }
h3 { color:#9b59b6; font-weight:600; }
p, li { color:#d0d0e8; }
.kpi-card { background:linear-gradient(135deg,#1e0a3c,#0d2b3e);
            border:1px solid #9b59b6; border-radius:14px;
            padding:24px 18px; text-align:center;
            box-shadow:0 4px 22px rgba(155,89,182,.28); }
.kpi-val  { font-size:2.5rem; font-weight:900;
            background:linear-gradient(90deg,#9b59b6,#1abc9c);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.kpi-lbl  { font-size:.78rem; color:#9090b8; margin-top:4px;
            text-transform:uppercase; letter-spacing:1.2px; }
.divider  { border:none; border-top:1px solid #2a1a4e; margin:28px 0; }
[data-testid="stMetric"]       { background:#160929; border-radius:10px;
                                  border:1px solid #2a1a4e; padding:14px; }
[data-testid="stMetricValue"]  { color:#1abc9c !important; }
[data-testid="stMetricLabel"]  { color:#9090b8 !important; }
.stTabs [data-baseweb="tab"]   { color:#9090b8; }
.stTabs [aria-selected="true"] { color:#1abc9c !important;
                                  border-bottom-color:#1abc9c !important; }
.stButton>button { background:linear-gradient(90deg,#9b59b6,#1abc9c);
                   color:#fff; border:none; border-radius:8px;
                   font-weight:600; padding:.4rem 1.4rem; }
.stCaption  { color:#7878a0 !important; font-style:italic; font-size:.82rem; }
.stDataFrame { border:1px solid #2a1a4e; border-radius:10px; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════
PURPLE     = "#9b59b6"
TEAL       = "#1abc9c"
RED        = "#e74c3c"
CHART_BG   = "rgba(0,0,0,0)"
GRID_COLOR = "#2a1a4e"
FONT_COLOR = "#c8c8e8"

BASE_LAYOUT = dict(
    paper_bgcolor = CHART_BG,
    plot_bgcolor  = CHART_BG,
    font          = dict(color=FONT_COLOR, family="Inter, sans-serif"),
    xaxis         = dict(gridcolor=GRID_COLOR, zeroline=False),
    yaxis         = dict(gridcolor=GRID_COLOR, zeroline=False),
    margin        = dict(l=50, r=20, t=55, b=45),
    legend        = dict(bgcolor="rgba(0,0,0,0)", font=dict(color=FONT_COLOR)),
)

def lay(**kwargs):
    d = dict(BASE_LAYOUT)
    d.update(kwargs)
    return d

def divider():
    st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  DATA LOADING  —  bulletproof multi-path + inline fallback generator
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data
def load_data() -> pd.DataFrame:
    # Build candidate paths (works locally AND on Streamlit Cloud)
    candidates = [
        Path(__file__).parent / "safestage_data.csv",
        Path("safestage_data.csv"),
    ]
    # Auto-discover any /mount/src/<repo>/ subfolder on Streamlit Cloud
    mount = Path("/mount/src")
    if mount.exists():
        for sub in sorted(mount.iterdir()):
            candidates.append(sub / "safestage_data.csv")
        candidates.append(mount / "safestage_data.csv")

    df = None
    for p in candidates:
        try:
            if p.exists():
                df = pd.read_csv(p)
                break
        except Exception:
            continue

    # ── Inline fallback: generate 2 000 rows if CSV still not found ───────────
    if df is None:
        st.info("ℹ️  safestage_data.csv not located — generating synthetic data on the fly.")
        rng = np.random.default_rng(42)
        n   = 2000
        countries = ["USA","UK","India","Canada","Australia",
                     "Germany","France","Brazil","Japan","Singapore"]
        genders   = ["Male","Female","Non-binary","Prefer not to say"]
        sub_type  = rng.choice(["Free","Premium"], n, p=[0.60, 0.40])
        is_prem   = sub_type == "Premium"
        sb = rng.integers(5, 10, n)
        sa = np.minimum(rng.integers(1, 7, n), sb)
        df = pd.DataFrame({
            "User_ID":             [f"USR{i:05d}" for i in range(1, n+1)],
            "Age":                 rng.integers(16, 65, n),
            "Country":             rng.choice(countries, n),
            "Gender":              rng.choice(genders, n),
            "Subscription_Type":   sub_type,
            "Time_to_Click_Buy_ms":np.where(is_prem,rng.integers(800,8000,n),rng.integers(500,20000,n)),
            "Biometric_Verified":  np.where(is_prem,rng.choice(["Yes","No"],n,p=[.85,.15]),
                                                     rng.choice(["Yes","No"],n,p=[.40,.60])),
            "Historical_Spend":    np.round(np.where(is_prem,rng.uniform(200,3000,n),
                                                              rng.uniform(20,800,n)),2),
            "Waitlist_Time_Min":   rng.integers(1,180,n),
            "Events_Attended":     np.where(is_prem,rng.integers(3,30,n),rng.integers(0,10,n)),
            "Price_Paid":          np.round(rng.uniform(25,500,n),2),
            "Mood_Score":          np.round(np.where(is_prem,rng.uniform(6,10,n),rng.uniform(3,9,n)),1),
            "Stress_Level_Before": sb,
            "Stress_Level_After":  sa,
            "App_Usage_Min":       np.where(is_prem,rng.integers(15,120,n),rng.integers(2,60,n)),
            "Affirmations_Viewed": rng.integers(0,20,n),
            "Streak_Days":         np.where(is_prem,rng.integers(3,90,n),rng.integers(0,20,n)),
            "User_Satisfaction":   np.round(np.where(is_prem,rng.uniform(6,10,n),rng.uniform(2,9,n)),1),
            "Bought_Concert_Tix":  rng.choice([1,0],n,p=[.65,.35]),
            "Bought_Sports_Tix":   rng.choice([1,0],n,p=[.45,.55]),
            "Used_Resale_Market":  np.where(is_prem,rng.choice([1,0],n,p=[.55,.45]),
                                                     rng.choice([1,0],n,p=[.25,.75])),
            "Watched_Livestream":  rng.choice([1,0],n,p=[.50,.50]),
            "Joined_Fan_Club":     np.where(is_prem,rng.choice([1,0],n,p=[.60,.40]),
                                                     rng.choice([1,0],n,p=[.20,.80])),
        })

    # Derived columns
    df["Stress_Reduction"] = df["Stress_Level_Before"] - df["Stress_Level_After"]
    df["Engagement_Score"] = (df[["App_Usage_Min","Affirmations_Viewed","Events_Attended"]]
                              .mean(axis=1).round(2))
    df["Sub_Encoded"]      = df["Subscription_Type"].map({"Free": 0, "Premium": 1})
    return df

DF_FULL = load_data()

# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🎟️ SafeStage")
    st.markdown("*Anti-Scalper Analytics Hub*")
    st.markdown("---")
    page = st.radio("📄 **Page**", [
        "1 · Overview & EDA",
        "2 · Correlation Analysis",
        "3 · Classification",
        "4 · Clustering Personas",
        "5 · Association Rules",
        "6 · Regression",
    ])
    st.markdown("---")
    st.markdown("### 🔍 Filters")
    sel_gender  = st.multiselect("Gender",
                                 sorted(DF_FULL["Gender"].unique()),
                                 default=sorted(DF_FULL["Gender"].unique()))
    sel_sub     = st.multiselect("Subscription Type",
                                 sorted(DF_FULL["Subscription_Type"].unique()),
                                 default=sorted(DF_FULL["Subscription_Type"].unique()))
    sel_country = st.multiselect("Country",
                                 sorted(DF_FULL["Country"].unique()),
                                 default=sorted(DF_FULL["Country"].unique()))
    st.markdown("---")
    st.caption("SafeStage v1.0 · Streamlit")

df = DF_FULL[
    DF_FULL["Gender"].isin(sel_gender) &
    DF_FULL["Subscription_Type"].isin(sel_sub) &
    DF_FULL["Country"].isin(sel_country)
].copy()

if df.empty:
    st.warning("⚠️ No data matches the current filters. Please adjust your selections.")
    st.stop()


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 1 — OVERVIEW & EDA
# ██████████████████████████████████████████████████████████████████████████████
if page == "1 · Overview & EDA":

    st.markdown("# 🎟️ SafeStage — Overview & Exploratory Analysis")
    st.markdown(f"Showing **{len(df):,}** users after filters &nbsp;|&nbsp; Full dataset: **2,000 records**")
    divider()

    st.markdown("## 📌 Key Performance Indicators")
    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        (f"{len(df):,}",                         "Total Users"),
        (f"{df['Stress_Reduction'].mean():.2f}",  "Avg Stress Reduction"),
        (f"{df['Sub_Encoded'].mean()*100:.1f}%",  "% Premium Users"),
        (f"{df['Mood_Score'].mean():.2f}",        "Avg Post-Purchase Mood"),
    ]
    for col, (val, lbl) in zip([k1, k2, k3, k4], kpis):
        with col:
            st.markdown(f"""
            <div class="kpi-card">
              <div class="kpi-val">{val}</div>
              <div class="kpi-lbl">{lbl}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    divider()
    st.markdown("## 📊 Exploratory Charts")

    c1, c2 = st.columns(2)
    with c1:
        sub_cnt = df["Subscription_Type"].value_counts().reset_index()
        sub_cnt.columns = ["Type","Count"]
        fig = px.pie(sub_cnt, names="Type", values="Count",
                     color_discrete_sequence=[PURPLE, TEAL],
                     title="Subscription Type Distribution", hole=0.42)
        fig.update_traces(textinfo="percent+label", textfont_color=FONT_COLOR)
        fig.update_layout(**lay())
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Premium users are SafeStage's core revenue segment. A healthy Premium ratio (≥ 35%) signals product–market fit and funds ongoing investment in biometric verification and bot-detection infrastructure. Growing this share through targeted upsell campaigns is the #1 commercial priority.")

    with c2:
        ctry = df["Country"].value_counts().reset_index()
        ctry.columns = ["Country","Users"]
        fig = px.bar(ctry, x="Country", y="Users",
                     color="Users", color_continuous_scale=[PURPLE, TEAL],
                     title="Users by Country")
        fig.update_layout(**lay(coloraxis_showscale=False))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Geographic distribution surfaces where anti-scalper demand is strongest. High-concentration markets like USA, UK, and India are prime candidates for localised marketing and regional venue-partner agreements. Smaller markets represent low-competition expansion opportunities.")

    c3, c4 = st.columns(2)
    with c3:
        fig = px.histogram(df, x="Age", nbins=25, color_discrete_sequence=[TEAL],
                           title="Age Distribution of SafeStage Users",
                           labels={"Age":"Age (years)","count":"Users"})
        fig.update_layout(**lay())
        st.plotly_chart(fig, use_container_width=True)
        st.caption("The 18–35 cohort dominates, aligning with digital-native concert-goers most frustrated by scalper bots and inflated resale prices. SafeStage's biometric and identity-linked ticketing directly targets this demographic's key pain points, making them ideal early adopters and word-of-mouth advocates.")

    with c4:
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=df["Stress_Level_Before"], name="Before Purchase",
                                   marker_color=RED,  opacity=0.72, nbinsx=10))
        fig.add_trace(go.Histogram(x=df["Stress_Level_After"],  name="After Purchase",
                                   marker_color=TEAL, opacity=0.72, nbinsx=10))
        fig.update_layout(**lay(barmode="overlay",
                                title="Stress Level: Before vs After Ticket Purchase",
                                xaxis_title="Stress Level (1–10)", yaxis_title="Count"))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("SafeStage's fair-pricing model measurably reduces post-purchase stress — the leftward shift of the 'After' distribution is the app's core wellness value proposition. This data can anchor mental-health-focused marketing narratives and differentiate SafeStage from scalper-riddled marketplaces in investor pitches.")

    divider()
    st.markdown("### 🔬 Time to Click 'Buy' vs Price Paid")
    fig = px.scatter(df, x="Time_to_Click_Buy_ms", y="Price_Paid",
                     color="Subscription_Type",
                     color_discrete_map={"Premium": TEAL, "Free": PURPLE},
                     opacity=0.55,
                     title="Time to Click 'Buy' (ms) vs Price Paid ($)",
                     labels={"Time_to_Click_Buy_ms":"Time to Click Buy (ms)",
                             "Price_Paid":"Price Paid ($)"})
    fig.update_traces(marker=dict(size=5))
    fig.update_layout(**lay())
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Extremely low Time_to_Click_Buy_ms values (< 500 ms) are a strong bot-activity signal — no human reacts and clicks that fast. SafeStage can embed this metric in real-time transaction scoring to auto-flag and throttle automated purchases, protecting genuine fans and preserving face-value pricing integrity.")


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 2 — CORRELATION ANALYSIS
# ██████████████████████████████████████████████████████████████████████████████
elif page == "2 · Correlation Analysis":

    st.markdown("# 🔗 Correlation Analysis")
    st.markdown("Pearson correlation coefficients across all numerical features in the filtered dataset.")
    divider()

    num_cols    = df.select_dtypes(include=np.number).columns.tolist()
    corr_matrix = df[num_cols].corr().round(3)

    st.markdown("## Full Pearson Correlation Heatmap")
    fig = px.imshow(corr_matrix,
                    color_continuous_scale=[[0, RED],[0.5,"#160929"],[1, TEAL]],
                    zmin=-1, zmax=1, text_auto=".2f", aspect="auto",
                    title="Pearson Correlation Matrix — All Numerical Features")
    fig.update_layout(paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
                      font=dict(color=FONT_COLOR, size=9),
                      margin=dict(l=10,r=10,t=55,b=10), height=680)
    fig.update_xaxes(tickangle=45, tickfont=dict(size=9))
    fig.update_yaxes(tickfont=dict(size=9))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Dark teal = strong positive correlation; dark red = strong negative correlation. The matrix helps SafeStage's data team rapidly identify which features share information and which may introduce multicollinearity before training ML models. Highly correlated pairs can be consolidated to reduce model complexity.")

    divider()

    st.markdown("## 🏆 Top 10 Feature Pairs by Absolute Correlation")
    pairs = (corr_matrix.stack().reset_index()
             .rename(columns={"level_0":"A","level_1":"B",0:"r"}))
    pairs = pairs[pairs["A"] != pairs["B"]].copy()
    pairs["abs_r"] = pairs["r"].abs()
    pairs["pair"]  = pairs.apply(lambda row: "_".join(sorted([row["A"],row["B"]])), axis=1)
    top10 = pairs.drop_duplicates("pair").nlargest(10,"abs_r").reset_index(drop=True)
    top10["label"] = top10["A"] + "  ×  " + top10["B"]
    fig2 = px.bar(top10, x="abs_r", y="label", orientation="h",
                  color="r", color_continuous_scale=[[0,RED],[0.5,"#555"],[1,TEAL]],
                  text=top10["r"].apply(lambda v: f"{v:+.3f}"),
                  title="Top 10 Feature Pair Correlations (absolute value)",
                  labels={"abs_r":"| Pearson r |","label":""})
    fig2.update_layout(**lay(height=430,
                             yaxis=dict(autorange="reversed",gridcolor=GRID_COLOR,zeroline=False)))
    fig2.update_traces(textposition="outside", textfont_color=FONT_COLOR)
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("The ranked bar surfaces the most statistically meaningful feature relationships at a glance. High-correlation pairs such as Stress_Reduction × Mood_Score confirm SafeStage's wellness value proposition with hard data — ideal content for investor decks and press releases.")


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 3 — CLASSIFICATION
# ██████████████████████████████████████████████████████████████████████████████
elif page == "3 · Classification":

    from sklearn.linear_model    import LogisticRegression
    from sklearn.ensemble         import RandomForestClassifier
    from sklearn.model_selection  import train_test_split
    from sklearn.preprocessing    import StandardScaler
    from sklearn.metrics          import (accuracy_score, precision_score,
                                          recall_score, f1_score, confusion_matrix)

    st.markdown("# 🤖 Classification — Predict Premium Subscription")
    st.markdown("**Goal:** identify users most likely to upgrade to Premium.  \n"
                "**Features:** `Age · Historical_Spend · Events_Attended · Streak_Days · User_Satisfaction`")
    divider()

    FEATS  = ["Age","Historical_Spend","Events_Attended","Streak_Days","User_Satisfaction"]
    X = df[FEATS].values
    y = df["Sub_Encoded"].values

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    sc = StandardScaler()
    X_tr_s, X_te_s = sc.fit_transform(X_tr), sc.transform(X_te)

    lr = LogisticRegression(max_iter=500, random_state=42)
    rf = RandomForestClassifier(n_estimators=200, random_state=42)
    lr.fit(X_tr_s, y_tr)
    rf.fit(X_tr_s, y_tr)

    def evaluate(model, Xte, yte, name):
        p = model.predict(Xte)
        return dict(Model=name,
                    Accuracy  = round(accuracy_score(yte, p),                   4),
                    Precision = round(precision_score(yte, p, zero_division=0), 4),
                    Recall    = round(recall_score(yte, p,    zero_division=0), 4),
                    F1        = round(f1_score(yte, p,        zero_division=0), 4)), p

    lr_met, lr_pred = evaluate(lr, X_te_s, y_te, "Logistic Regression")
    rf_met, rf_pred = evaluate(rf, X_te_s, y_te, "Random Forest")

    st.markdown("## 📋 Model Comparison — Metrics")
    met_df = pd.DataFrame([lr_met, rf_met]).set_index("Model")
    st.dataframe(met_df.style.highlight_max(axis=0, color="#1a3d2e").format("{:.4f}"),
                 use_container_width=True)
    st.caption("Logistic Regression provides an auditable, regulation-friendly baseline; Random Forest typically wins on accuracy by learning non-linear feature interactions. SafeStage's CRM team can feed the winning model's probability scores into targeted upsell notification pipelines, maximising Premium conversion ROI.")

    divider()

    st.markdown("## 🔢 Confusion Matrices")
    def cm_fig(yte, ypred, title):
        cm = confusion_matrix(yte, ypred)
        fig = px.imshow(cm, text_auto=True,
                        x=["Pred: Free","Pred: Premium"],
                        y=["Act: Free","Act: Premium"],
                        color_continuous_scale=[[0,"#160929"],[1,TEAL]], title=title)
        fig.update_layout(paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
                          font=dict(color=FONT_COLOR), margin=dict(l=10,r=10,t=55,b=10))
        return fig

    cc1, cc2 = st.columns(2)
    with cc1: st.plotly_chart(cm_fig(y_te, lr_pred, "Logistic Regression"), use_container_width=True)
    with cc2: st.plotly_chart(cm_fig(y_te, rf_pred, "Random Forest"),        use_container_width=True)
    st.caption("False Positives waste personalisation budget on unlikely converters; False Negatives miss genuine upsell opportunities. Minimising both error types directly improves SafeStage's CAC and LTV ratios — two metrics scrutinised in Series A due diligence.")

    divider()

    st.markdown("## 🌟 Random Forest — Feature Importance")
    imp_df = pd.DataFrame({"Feature":FEATS,"Importance":rf.feature_importances_}).sort_values("Importance")
    fig = px.bar(imp_df, x="Importance", y="Feature", orientation="h",
                 color="Importance", color_continuous_scale=[PURPLE,TEAL],
                 title="Feature Importance for Premium Prediction")
    fig.update_layout(**lay(coloraxis_showscale=False))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("High-importance features like Historical_Spend and Streak_Days reveal the behavioural traits that most reliably predict Premium conversion. The product team should prioritise features that reinforce these traits — loyalty streaks, early-access drops, spend milestone rewards — in the next roadmap cycle.")


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 4 — CLUSTERING PERSONAS
# ██████████████████████████████████████████████████████████████████████████████
elif page == "4 · Clustering Personas":

    from sklearn.cluster       import KMeans
    from sklearn.preprocessing import StandardScaler

    st.markdown("# 👥 User Persona Clustering  —  K-Means (k = 3)")
    st.markdown("Unsupervised segmentation on: "
                "`Age · Historical_Spend · Events_Attended · Streak_Days · User_Satisfaction`")
    divider()

    CLUSTER_FEATS  = ["Age","Historical_Spend","Events_Attended","Streak_Days","User_Satisfaction"]
    PERSONA_MAP    = {0:"Casual Fan", 1:"The Real Scalp-Hater", 2:"Power User"}
    PERSONA_COLORS = {"Casual Fan":PURPLE, "The Real Scalp-Hater":RED, "Power User":TEAL}

    Xc_s = StandardScaler().fit_transform(df[CLUSTER_FEATS].values)
    df["Persona"] = pd.Series(KMeans(n_clusters=3,random_state=42,n_init=12)
                               .fit_predict(Xc_s)).map(PERSONA_MAP).values

    st.markdown("## 🥧 Persona Distribution")
    pie_df = df["Persona"].value_counts().reset_index()
    pie_df.columns = ["Persona","Count"]
    fig = px.pie(pie_df, names="Persona", values="Count",
                 color="Persona", color_discrete_map=PERSONA_COLORS,
                 title="SafeStage User Personas", hole=0.44)
    fig.update_traces(textinfo="percent+label", textfont_color=FONT_COLOR)
    fig.update_layout(**lay())
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Three distinct fan archetypes emerge from unsupervised clustering. Understanding the relative size of each persona allows the marketing team to allocate budget proportionally — loyalty perks for Power Users, anti-scalping messaging for Real Scalp-Haters, and low-friction onboarding for Casual Fans.")

    divider()

    st.markdown("## 📊 Persona Feature Profiles (Mean Values)")
    profile = (df.groupby("Persona")[CLUSTER_FEATS].mean().reset_index()
                 .melt(id_vars="Persona", var_name="Feature", value_name="Mean"))
    fig2 = px.bar(profile, x="Feature", y="Mean", color="Persona",
                  barmode="group", color_discrete_map=PERSONA_COLORS,
                  title="Average Feature Values per Persona")
    fig2.update_layout(**lay())
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Profile bars expose each persona's average characteristics at a glance. 'Power Users' show high spend and event attendance — prime targets for SafeStage's Premium tier and exclusive early-access drops. 'Casual Fans' score lower on engagement metrics, indicating a need for re-activation campaigns.")

    divider()

    st.markdown("## 🔬 Historical Spend vs User Satisfaction by Persona")
    fig3 = px.scatter(df, x="Historical_Spend", y="User_Satisfaction",
                      color="Persona", color_discrete_map=PERSONA_COLORS, opacity=0.60,
                      title="Spend vs Satisfaction — Persona Clusters",
                      labels={"Historical_Spend":"Historical Spend ($)",
                              "User_Satisfaction":"User Satisfaction (1–10)"})
    fig3.update_traces(marker=dict(size=5))
    fig3.update_layout(**lay())
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("The spend–satisfaction relationship validates SafeStage's core hypothesis: users who spend more are also more satisfied when scalping is eliminated. This cluster-level evidence can be presented to venue partners as proof that a fair-pricing ecosystem disproportionately benefits the highest-value customers.")


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 5 — ASSOCIATION RULES
# ██████████████████████████████████████████████████████████████████████████████
elif page == "5 · Association Rules":

    st.markdown("# 🔗 Association Rule Mining  —  Apriori")
    st.markdown("Binary basket: `Bought_Concert_Tix · Bought_Sports_Tix · "
                "Used_Resale_Market · Watched_Livestream · Joined_Fan_Club`")
    divider()

    try:
        from mlxtend.frequent_patterns import apriori, association_rules

        BIN_COLS  = ["Bought_Concert_Tix","Bought_Sports_Tix",
                     "Used_Resale_Market","Watched_Livestream","Joined_Fan_Club"]
        basket    = df[BIN_COLS].astype(bool)
        freq_sets = apriori(basket, min_support=0.08, use_colnames=True)
        rules     = association_rules(freq_sets, metric="confidence", min_threshold=0.45)

        if rules.empty:
            st.warning("No rules found with current filters. Please widen your sidebar selections.")
        else:
            rules = rules.sort_values("lift", ascending=False).reset_index(drop=True)
            rules["antecedents"] = rules["antecedents"].apply(lambda s: ", ".join(list(s)))
            rules["consequents"] = rules["consequents"].apply(lambda s: ", ".join(list(s)))
            show_cols = ["antecedents","consequents","support","confidence","lift","leverage","conviction"]
            top15 = rules[show_cols].head(15).round(4)

            st.markdown("## 📋 Top 15 Association Rules (sorted by Lift)")
            st.dataframe(
                top15.style
                     .background_gradient(subset=["lift"],       cmap="BuGn")
                     .background_gradient(subset=["confidence"], cmap="Purples")
                     .format({"support":"{:.4f}","confidence":"{:.4f}","lift":"{:.4f}",
                              "leverage":"{:.4f}","conviction":"{:.4f}"}),
                use_container_width=True)
            st.caption("High-lift rules reveal non-obvious behavioural bundles invisible to siloed analytics. If 'Joined_Fan_Club → Watched_Livestream' shows high lift, SafeStage should bundle fan-club membership with free livestream access to boost digital engagement and reduce physical ticket demand — a direct anti-scalping lever.")

            divider()

            st.markdown("## 🔬 Support vs Confidence  (bubble size = Lift)")
            rules["Rule"] = rules["antecedents"] + "  →  " + rules["consequents"]
            fig = px.scatter(rules, x="support", y="confidence",
                             size="lift", color="lift",
                             color_continuous_scale=[PURPLE, TEAL],
                             hover_data=["Rule","lift"],
                             title="Support vs Confidence — All Mined Rules",
                             labels={"support":"Support","confidence":"Confidence"})
            fig.update_layout(**lay())
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Rules in the top-right quadrant (high support AND high confidence) are the most actionable product insights. SafeStage's engineering team should implement these as automated 'You might also like' recommendation triggers within the app's ticket-discovery feed.")

    except ImportError:
        st.error("⚠️  `mlxtend` is not installed.")
        st.code("pip install mlxtend", language="bash")
        st.info("Add `mlxtend` to requirements.txt, install it, and restart the Streamlit server.")


# ██████████████████████████████████████████████████████████████████████████████
#  PAGE 6 — REGRESSION
# ██████████████████████████████████████████████████████████████████████████████
elif page == "6 · Regression":

    from sklearn.linear_model    import LinearRegression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing   import StandardScaler
    from sklearn.metrics         import r2_score, mean_absolute_error, mean_squared_error

    st.markdown("# 📈 Regression — Predict Mood Score & Stress Reduction")
    divider()

    REG_FEATS = ["Age","Historical_Spend","Events_Attended","App_Usage_Min",
                 "Streak_Days","Affirmations_Viewed","User_Satisfaction","Price_Paid"]

    def run_model(target_col, target_label):
        Xr, yr = df[REG_FEATS].values, df[target_col].values
        Xtr, Xte, ytr, yte = train_test_split(Xr, yr, test_size=0.25, random_state=42)
        sc = StandardScaler()
        Xtr_s, Xte_s = sc.fit_transform(Xtr), sc.transform(Xte)
        m  = LinearRegression().fit(Xtr_s, ytr)
        yp = m.predict(Xte_s)
        r2   = round(r2_score(yte, yp),                   4)
        mae  = round(mean_absolute_error(yte, yp),         4)
        rmse = round(np.sqrt(mean_squared_error(yte, yp)), 4)
        coef = (pd.DataFrame({"Feature":REG_FEATS,"Coefficient":m.coef_.round(4)})
                  .sort_values("Coefficient", key=abs, ascending=False)
                  .reset_index(drop=True))
        return r2, mae, rmse, coef

    tab1, tab2 = st.tabs(["🎵  Model 1 — Predict Mood Score",
                           "😌  Model 2 — Predict Stress Reduction"])

    for tab, (target, label) in zip(
        [tab1, tab2],
        [("Mood_Score","Mood Score"), ("Stress_Reduction","Stress Reduction")]
    ):
        with tab:
            r2, mae, rmse, coef_df = run_model(target, label)

            st.markdown(f"### 📐 Model Performance  —  {label}")
            m1, m2, m3 = st.columns(3)
            m1.metric("R² Score", f"{r2:.4f}")
            m2.metric("MAE",      f"{mae:.4f}")
            m3.metric("RMSE",     f"{rmse:.4f}")
            st.caption(f"R² = {r2:.3f} means the model explains {r2*100:.1f}% of variance in {label}. "
                       "SafeStage can use this model to personalise the post-purchase experience — "
                       "predicting who will feel most satisfied and serving them targeted content "
                       "that deepens engagement, reduces churn, and encourages Premium upgrades.")

            divider()

            st.markdown(f"### 📊 Feature Coefficients  —  {label}")
            bar_colors = [TEAL if v > 0 else RED for v in coef_df["Coefficient"]]
            fig = go.Figure(go.Bar(
                x=coef_df["Coefficient"], y=coef_df["Feature"],
                orientation="h", marker_color=bar_colors,
                text=coef_df["Coefficient"].apply(lambda v: f"{v:+.4f}"),
                textposition="outside", textfont=dict(color=FONT_COLOR)))
            fig.update_layout(**lay(
                title=f"Regression Coefficients — {label}",
                xaxis_title="Coefficient (standardised)",
                yaxis=dict(autorange="reversed", gridcolor=GRID_COLOR, zeroline=False),
                height=390))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Teal bars are positive drivers (increase the target); red bars are negative drivers. "
                       "A high positive coefficient on Affirmations_Viewed for Stress Reduction validates "
                       "SafeStage's embedded wellness features as a genuine product differentiator — "
                       "strengthening the case for continued R&D investment in that area.")

            divider()

            st.markdown(f"### 📋 Full Coefficient Table  —  {label}")
            st.dataframe(
                coef_df.style
                       .bar(subset=["Coefficient"], color=[RED, TEAL], align="zero")
                       .format({"Coefficient":"{:+.4f}"}),
                use_container_width=True)
            st.caption("The coefficient table gives the data science team a transparent audit trail of what "
                       "drives predictions, supporting model explainability requirements. "
                       "Features with near-zero coefficients are candidates for removal in a leaner "
                       "production model, reducing inference latency on SafeStage's real-time scoring API.")
