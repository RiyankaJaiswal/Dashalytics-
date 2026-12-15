# Cyber Security Dashboard: analysis and real-data extension

Term project, B.Sc. (Honours) Data Science and AI, IIT Guwahati. Author: Riyanka Jaiswal [roll number].

## What this project contains
1. **Dashboard** on `data/datest_cyber.csv` (3,000 incidents, 2015-2024, 10 countries). Build guide in `powerbi/dax_measures.md`.
2. **Validation and SQL**: data checks and ten SQL queries (`src/analysis.py`, `sql/queries.sql`).
3. **Statistics**: ANOVA, Kruskal-Wallis, Spearman and uniformity tests on the project dataset.
4. **Real-data comparison** with the VERIS Community Database (`src/vcdb_comparison.py`).
5. **Models** to predict confirmed data disclosure in real breaches: a random split (`vcdb_model.py`) and a stricter time-based split (`vcdb_model_v2.py`).
6. **Text analysis** of real incident summaries (`src/vcdb_text.py`).
7. **Second real dataset**: CISA Known Exploited Vulnerabilities, joined to VCDB by year (`src/kev_analysis.py`).
8. **Star schema** for Power BI (`src/build_star_schema.py`) and **tests** (`tests/`).

## Main findings
- The project dataset looks **synthetic**: loss, users and resolution time fit uniform distributions, and no group difference is significant (all p > 0.15). Real breach data is heavily skewed and concentrated in a few sectors.
- A model on real data looks good with a random split (ROC-AUC 0.81) but **does not generalise to later years** (ROC-AUC 0.48-0.57 on 2021-2024). Incident type and year-to-year shifts in how incidents are recorded matter more than the features we have.
- Text classifiers on incident summaries reach ROC-AUC 0.88-0.98, but the labels were assigned from the same summaries by human coders, so this shows consistency of coding, not independent prediction.

## Run it
```bash
pip install -r requirements.txt
bash get_data.sh        # downloads VCDB and KEV into data/ (put datest_cyber.csv there too)
bash run_all.sh         # runs every script and the tests
```

## Limitations
VCDB is a convenience sample of publicly reported incidents. Only 224 incidents have a USD loss. KEV starts in 2021, so it overlaps VCDB for a few years only.

## Data sources
- Project dataset: `datest_cyber.csv` [add original source and licence].
- VERIS Community Database: https://github.com/vz-risk/VCDB
- CISA KEV: https://github.com/cisagov/kev-data

## AI assistance
Code and drafts were produced with help from Claude (Anthropic). [Author to confirm: I ran all scripts, checked the outputs against the data, and understand the work.]
