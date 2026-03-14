# 🎟️ SafeStage Analytics Dashboard

> **Next-gen anti-scalper ticketing intelligence — built with Streamlit, scikit-learn & Plotly.**

SafeStage is a ticketing platform that eliminates scalpers through identity-linked ticketing and a fair-price closed-loop resale ecosystem. This analytics dashboard delivers a full data science workflow on 2,000 synthetic user records.

---

## 🖼️ Dashboard Pages

| # | Page | Contents |
|---|------|----------|
| 1 | Overview & EDA | 4 KPI cards · Subscription pie · Country bar · Age histogram · Stress overlay · Bot-detection scatter |
| 2 | Correlation | Full Pearson heatmap · Top-10 ranked bar |
| 3 | Classification | Logistic Regression vs Random Forest · Metrics · Confusion matrices · Feature importance |
| 4 | Clustering | K-Means k=3 personas · Pie · Profile bar · Spend vs Satisfaction scatter |
| 5 | Association Rules | Apriori · Top-15 rules table · Support vs Confidence scatter |
| 6 | Regression | Linear regression for Mood Score & Stress Reduction · R² · MAE · RMSE · Coefficients |

---

## 📁 Project Structure

```
safestage/
├── app.py                 # Streamlit application (single file, ~580 lines)
├── safestage_data.csv     # 2,000-row synthetic dataset (23 columns)
├── requirements.txt       # Python dependencies
└── README.md
```

> **Important:** `app.py` and `safestage_data.csv` must be in the **same folder**.  
> If the CSV is missing, the app auto-generates 2,000 rows of synthetic data on startup.

---

## ⚙️ Local Setup

```bash
# 1. Clone
git clone https://github.com/your-username/safestage.git
cd safestage

# 2. Virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## ☁️ Deploy to Streamlit Community Cloud

1. Push **all 4 files** to a public GitHub repository
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Select repo · branch: `main` · Main file: `app.py`
4. Click **Deploy**

> ✅ The app works even if `safestage_data.csv` is missing — it generates data automatically.  
> But committing the CSV gives you consistent, reproducible results.

### Verify your repo has all files:
```bash
git add app.py safestage_data.csv requirements.txt README.md
git commit -m "Add all SafeStage files"
git push
```

---

## 🗂️ Dataset Columns (`safestage_data.csv`)

| Column | Type | Description |
|--------|------|-------------|
| `User_ID` | string | USR00001 … USR02000 |
| `Age` | int | 16–65 |
| `Country` | string | 10 countries |
| `Gender` | string | Male / Female / Non-binary / Prefer not to say |
| `Subscription_Type` | string | Free / Premium |
| `Time_to_Click_Buy_ms` | int | ms to click Buy after page load |
| `Biometric_Verified` | string | Yes / No |
| `Historical_Spend` | float | Total spend last 12 months ($) |
| `Waitlist_Time_Min` | int | Minutes on waitlist |
| `Events_Attended` | int | Events attended |
| `Price_Paid` | float | Price of most recent ticket ($) |
| `Mood_Score` | float | Post-purchase mood (1–10) |
| `Stress_Level_Before` | int | Stress before purchase (1–10) |
| `Stress_Level_After` | int | Stress after purchase (1–10) |
| `App_Usage_Min` | int | Daily app usage (minutes) |
| `Affirmations_Viewed` | int | Wellness affirmations viewed |
| `Streak_Days` | int | Consecutive daily app use |
| `User_Satisfaction` | float | Overall satisfaction (1–10) |
| `Bought_Concert_Tix` | int | 1 / 0 |
| `Bought_Sports_Tix` | int | 1 / 0 |
| `Used_Resale_Market` | int | 1 / 0 |
| `Watched_Livestream` | int | 1 / 0 |
| `Joined_Fan_Club` | int | 1 / 0 |

**Derived at runtime:**

| Column | Formula |
|--------|---------|
| `Stress_Reduction` | `Stress_Level_Before − Stress_Level_After` |
| `Engagement_Score` | mean(`App_Usage_Min`, `Affirmations_Viewed`, `Events_Attended`) |
| `Sub_Encoded` | Free → 0, Premium → 1 |

---

## 🎨 Theme

| Token | Value |
|-------|-------|
| Primary | Purple `#9b59b6` |
| Accent | Teal `#1abc9c` |
| Negative | Red `#e74c3c` |
| Background | Deep navy `#0d0d1a` |

---

## 📄 License

MIT — free to use, modify, and distribute.

---

*SafeStage — making live events fair for genuine fans.*
