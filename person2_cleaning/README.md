# Person 2 (Data Engineer): cleaning, Part 14 to 18

| File | What it is |
|---|---|
| `BIT34503_HFMD_Part14-18_DataEngineer.ipynb` | Missing-value audit (MCAR vs MAR), outlier decisions, rolling outbreak threshold, scaling, export |
| `hfmd_southern_weekly_master_final.csv` | Final clean weekly table, 547 weeks (Jul 2009 to 2019). Use this one for modelling |
| `hfmd_southern_weekly_scaled.csv` | Same weeks, numeric features z-scaled (StandardScaler fitted on 2009 to 2017 only) |
| `data_dictionary.csv` | Meaning and source of every column |

Key decisions:
- Week ending 2011-01-01 had 0 cases between busy weeks: treated as a MAR reporting gap, linearly interpolated, flagged in `imputed`; the original value stays in `cases_reported`.
- Outliers (the 2018 wave, Dec 2014 floods, 2014 dry spell) are real events and are kept.
- Outbreak label: cases above the mean + 2 SD of the previous 52 weeks, the same rule the dashboard uses.
