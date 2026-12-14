# Détection des faux comptes — Cresci-2017 (8 groups)

Machine Learning mini-project · FST Fès · 2026–2027

A model that classifies a Twitter account as **genuine** or **fake**, trained on 8 groups of the Cresci-2017 dataset
(11,017 accounts: genuine accounts, 3 social spambot groups, 4 traditional spambot groups), explained with SHAP,
and tested on bot types it has never seen.

## Results

| | F1 | Precision | Recall | ROC-AUC |
|---|---|---|---|---|
| LightGBM — 5-fold cross-validation | 0.990 | 0.993 | 0.987 | 0.997 |
| **LightGBM — test set (used once)** | **0.991** | **0.996** | **0.986** | **0.9965** |

- Social spambots never seen in training: **23% caught** (with age features: 15%).
- Multi-class (human / social spambot / traditional spambot): macro F1 **0.985**.
- On accounts with tweets, the profile alone reaches F1 0.991 (0.993 with tweets); this subset is too narrow to test unseen bots.

## Project layout

```
notebooks/fake_account_detection.ipynb   the whole project, explained step by step (also as .html)
src/features.py                          profile feature code, shared by the notebook and the app
app/streamlit_app.py                     demo: enter a profile, get a probability and its SHAP explanation
models/                                  best_model.joblib, best_model.json, cv_results.csv
story/index.html                         the project told as an anime (open in a browser)
report/rapport.pdf                       final report in French, 25 pages, 30 figures (source: rapport.tex)
report/make_figures_full.py              re-runs the notebook and draws report/figures/full/*.png
presentation/presentation.pptx           defence slides (PowerPoint, speaker notes in French)
presentation/script_soutenance.pdf       roles, timing (10 min + 5 min demo) and speaking script
report/old/, presentation/old/           first versions (two-column report, Beamer slides)
data/raw/cresci-2017/                    the dataset (not to be redistributed, see below)
data/processed/                          numeric features only (no names, no texts)
notebooks/archive_2_groups/              first version on 2 groups (Kaggle copy), kept for reference
```

## Run it

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m jupyter lab notebooks/fake_account_detection.ipynb
.venv\Scripts\python -m streamlit run app/streamlit_app.py
```

The data: download `cresci-2017.csv.zip` from the Bot Repository
(https://botometer.osome.iu.edu/bot-repository/datasets.html), unzip it into `data/raw/cresci-2017/`, then unzip each
group's zip inside `datasets_full.csv/`. Reading the tweets takes about a minute; the result is cached in
`data/processed/tweet_features.csv`.

## Rebuild the report and slides

Needs a LaTeX distribution (MiKTeX) and Node.js. From the project folder:

```powershell
.venv\Scripts\python report\make_figures.py
.venv\Scripts\python report\make_figures_full.py
cd report; pdflatex rapport.tex; pdflatex rapport.tex; cd ..
node presentation\build_pptx.js
.venv\Scripts\python presentation\make_script.py
cd presentation; pdflatex script_soutenance.tex; cd ..
```

`make_figures.py` draws the pipeline diagram; `make_figures_full.py` takes about 5 minutes.
`build_pptx.js` needs Node.js with `pptxgenjs` (`npm install pptxgenjs`); `make_script.py` needs `python-pptx`.

## Data licence

Cresci et al., *The paradigm-shift of social spambots*, WWW 2017 Companion. Released by IIT-CNR **for research purposes
only**; redistribution must keep the archive's READ.ME disclaimer. Do not publish the raw data with this project.
# Detection_faux_comptes_ML
