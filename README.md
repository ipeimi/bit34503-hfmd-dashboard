# HFMD Early Warning Dashboard for Southern Malaysia

BIT34503 Data Science, Section 3, Group 9, UTHM

**Live dashboard:** https://hfmd-group9-uthm.streamlit.app

Hand, foot and mouth disease (HFMD) spreads fast among children under five, especially in nurseries and kindergartens. In the worst week in our data (ending 4 August 2018), the southern region recorded 817 cases against an alert level of 391. By the time a spike like that is counted, it is too late to prepare.

This project predicts the risk of an HFMD outbreak one week ahead for Johor, Melaka and Negeri Sembilan, and turns that risk into a Green, Amber or Red alert with a suggested action. It supports SDG 3 (Good Health and Well-Being).

## Data

| Source | What we used | Period |
|---|---|---|
| [HFMD Dataset](https://doi.org/10.17632/fkr7cwf6j8.1), Khoo (2023), Mendeley Data, from MOH/IMR records (CC BY 4.0) | Daily HFMD cases, southern region | 2009–2019 |
| [Open-Meteo Historical Weather API](https://open-meteo.com) | Daily temperature, rainfall and humidity at Batu Pahat (1.75°N, 103.00°E) | 2009–2019 |
| DOSM | Population aged 0–4, Johor, Melaka and Negeri Sembilan | 2009–2019 |
| MOE school calendar | School holiday weeks | 2009–2019 |

Cleaning notes:

- The rainfall and humidity columns in the source file were swapped. The "rain" column matched real humidity from Open-Meteo (r = 0.77) and averaged 81, so we switched them back.
- Negative rainfall values were clipped to 0.
- One zero-case week (New Year holiday, 2011) was treated as missing at random and filled by interpolation. The original value is kept.
- Daily data was rolled up to weeks (Sunday to Saturday) and merged by week. Result: 547 weeks, July 2009 to December 2019.
- A week counts as an outbreak when cases exceed the previous 52 weeks' mean plus 2 standard deviations. That gives 64 outbreak weeks.

## What we found

- A typical week has 61 cases (median), but the 2018 wave peaked at 817.
- Holiday weeks average 38% fewer cases than school weeks (55 vs 90; Welch t-test and Mann-Whitney both p < 0.001). This is a link, not proof of cause.
- Temperature is weakly linked to cases (r = 0.26). Rainfall two weeks earlier has almost no link (r = −0.05).

## Model

Logistic Regression, trained on 2009–2017 and tested on 2018–2019. Features: cases in the last 1–2 weeks, temperature, rainfall and humidity lagged 1–4 weeks, school holidays and week of year.

| Model | ROC-AUC, test (2018–2019) | ROC-AUC, cross-validation |
|---|---|---|
| Logistic Regression | 0.915 | 0.845 |
| Random Forest | 0.735 | 0.726 |

At a 50% cut-off the model caught all 13 outbreak weeks in the test years, with 55 false alarms (precision 19%). At 70% it caught 12 of 13, with 36 false alarms. We chose to favour recall, because missing an outbreak costs more than an early warning that turns out unneeded.

Alert levels and actions:

| Level | Risk | Suggested action |
|---|---|---|
| Green | below 40% | Routine surveillance |
| Amber | 40–70% | Notify nurseries, kindergartens and parents |
| Red | 70% and above | Sanitise premises, prepare clinics, consider closing classes for 10 days |

The Amber and Red cut-offs can be changed from the dashboard sidebar.

## The dashboard

- **Summary tiles and alert:** cases, threshold, risk and suggested action for the selected week.
- **Fever chart:** weekly cases against the outbreak threshold, with school holidays shaded and weekly risk below.
- **What drives HFMD:** school vs holiday weeks, and the weather relationships.
- **Model performance:** confusion matrix, recall and precision, and a comparison with a simple "last week was above threshold" rule.
- **What-if simulator:** enter recent case counts and conditions, and the model gives next week's risk.
- **Data:** the full weekly table, downloadable as CSV.

## Repository

| Path | Contents |
|---|---|
| `app.py` | Streamlit dashboard |
| `hfmd_dashboard_data.csv` | Weekly data with model risk and alert level (547 weeks) |
| `model_params.json` | Logistic Regression weights and scaling, used by the what-if simulator |
| `person2_cleaning/` | Data cleaning and ETL notebook, master and scaled datasets, data dictionary |
| `architecture_flowchart.png`, `01`–`04_*.png` | Figures used on the poster |
| `assets/` | Images used in the dashboard |
| `.streamlit/config.toml` | Dashboard colour theme |
| `requirements.txt` | Python packages |

To run it locally:

```
pip install -r requirements.txt
streamlit run app.py
```

## Limitations

- The case data ends in 2019.
- Weather comes from one location (Batu Pahat) for the whole region.
- The test years contain only 13 outbreak weeks, so the results rest on a small number of events.

## Team

| Name | Matric no. | Role |
|---|---|---|
| Mohamad Irfan bin Mohd Kamili | AI240015 | Project Lead |
| Muhammad Mualimin bin Muie | AI240018 | Data Acquisition and ETL |
| Muhammad Faiz Ikhwan bin Kamarudin | AI240014 | EDA and Diagnostic Analysis |
| Muhammad Hakimi Fikri bin Mohd Padzlan | AI240071 | Predictive ML and Prescriptive Rules |
| Muhammad Imaduddin bin Sumail | AI240041 | Dashboard and Poster |
