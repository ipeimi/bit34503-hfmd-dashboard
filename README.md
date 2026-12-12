# HFMD Early Warning Dashboard (SDG 3)
BIT34503 Data Science · Section 3 · Group 9 · UTHM

Live Streamlit dashboard that shows weekly HFMD cases in southern Malaysia, the outbreak threshold, a Green / Amber / Red outbreak risk for each week, and the action to take.

## Files
| File | What it is |
|---|---|
| `app.py` | The dashboard |
| `requirements.txt` | Packages Streamlit Cloud installs |
| `hfmd_dashboard_data.csv` | Weekly data and model risk (exported by the notebook, Part 5) |
| `model_params.json` | Logistic Regression weights, for the live what-if prediction |
| `.streamlit/config.toml` | Colour theme |

## Run on your laptop (optional)
```
pip install -r requirements.txt
streamlit run app.py
```

## Put it online (about 10 minutes, free)
1. Go to github.com → **New repository** → name it `bit34503-hfmd-dashboard` → **Public** → Create.
2. Click **uploading an existing file** and drag in **all** the files above. The `.streamlit` folder is hidden on some computers: if it won't upload, skip it (only the colours change).
3. Click **Commit changes**.
4. Go to **share.streamlit.io** → sign in with GitHub → **Create app** → **Deploy a public app from GitHub**.
5. Repository: `your-username/bit34503-hfmd-dashboard`, branch `main`, main file `app.py`.
6. Optional: under **App URL**, type something short like `hfmd-group9`.
7. Click **Deploy**. Wait 2–3 minutes. You get a link like `https://hfmd-group9.streamlit.app`.

## Make the QR code for the poster
In Canva: **Apps → QR Code** → paste the dashboard link → **Generate** → drag it into the QR frame on the poster.
Test it with your phone before printing.

## Tip for presentation day
Streamlit Cloud apps go to sleep when no one opens them for a while. Open the link about 10 minutes before the pitch to wake it up.

## What the dashboard shows (for the pitch)
| Tab | Analytics type | What to say |
|---|---|---|
| Top tiles + alert box | Prescriptive | This week's cases, threshold, risk and the action to take |
| Fever chart | Descriptive + predictive | Cases vs threshold; yellow = school holidays; risk bars below |
| What drives HFMD | Diagnostic | 37% fewer cases in holiday weeks; temperature only weakly linked |
| Model performance | Predictive | Confusion matrix, recall/precision trade-off, honest comparison with a simple rule |
| What-if simulator | Predictive, live | Type last week's numbers → the model gives next week's risk |
| Data | — | Full table and CSV download |
