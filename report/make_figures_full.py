"""Toutes les figures détaillées du rapport, recalculées à partir des données.

Le script ré-exécute le code du notebook (mêmes graines, mêmes découpages, mêmes modèles),
sans écrire dans models/, puis dessine les figures dans report/figures/full/.
Lancer depuis la racine du projet :  .venv\\Scripts\\python report\\make_figures_full.py   (≈ 6 min)
"""
import os, sys, json, time, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "figures" / "full"
OUT.mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import nbformat

# ---------------------------------------------------------------- 1. ré-exécuter le notebook
os.chdir(ROOT / "notebooks")
nb = nbformat.read(ROOT / "notebooks" / "fake_account_detection.ipynb", 4)
ns = {"display": lambda *a, **k: None, "__name__": "__nb__"}
plt.show = lambda *a, **k: plt.close("all")
t0 = time.time()
for i, c in enumerate(nb.cells):
    if c.cell_type != "code" or "joblib.dump" in c.source:      # ne réécrit pas le modèle livré
        continue
    src = "\n".join(l for l in c.source.splitlines() if not l.lstrip().startswith(("%", "!")))
    exec(compile(src, f"cell{i}", "exec"), ns)
    plt.close("all")
print(f"notebook re-run in {time.time() - t0:.0f} s")
globals().update({k: v for k, v in ns.items() if not k.startswith("__")})
plt.show = lambda *a, **k: None

import seaborn as sns
from sklearn.base import clone
from sklearn.metrics import (roc_curve, precision_recall_curve, auc, confusion_matrix, f1_score,
                             precision_score, recall_score, classification_report)
from sklearn.model_selection import learning_curve
import shap

# ---------------------------------------------------------------- 2. style
sns.set_theme(style="whitegrid", font="DejaVu Sans")
plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10,
                     "legend.fontsize": 9, "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight"})
COL = {"human": "#2b5c8a", "social spambot": "#b3263a", "traditional spambot": "#d08a1e"}
GCOL = {g: COL[TYPE_OF[g]] for g in GROUPS}
MCOL = {"Logistic Regression": "#8a91a0", "Random Forest": "#2b8a5c", "LightGBM": "#b3263a", "MLP": "#2b5c8a"}
SHORT = {g: g.replace("traditional_spambots_", "trad_").replace("social_spambots_", "social_")
         .replace("genuine_accounts", "genuine") for g in GROUPS}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print("  saved", name)


def letter(ax, s):
    t = ax.get_title() or ax.get_title(loc="left")
    ax.set_title("")
    ax.set_title(f"({s}) " + t.split(") ", 1)[-1] if t.startswith("(") else f"({s}) " + t, loc="left")


FIGS = []
def figure(fn):
    FIGS.append(fn)
    return fn

ORDER = list(raw["group"].value_counts().index)

# ---------------------------------------------------------------- 3. figures
@figure
def f02_dataset():
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2), gridspec_kw={"width_ratios": [1.5, 1, 1.2]})
    vc = raw["group"].value_counts()
    ax[0].barh([SHORT[g] for g in vc.index][::-1], vc.values[::-1], color=[GCOL[g] for g in vc.index][::-1])
    for i, v in enumerate(vc.values[::-1]): ax[0].text(v + 40, i, f"{v:,}".replace(",", " "), va="center", fontsize=9)
    ax[0].set(title="Comptes par groupe", xlim=(0, 4200)); letter(ax[0], "a")
    t = meta["type"].value_counts()
    ax[1].pie(t.values, labels=[f"{k}\n{v / t.sum():.1%}" for k, v in t.items()], colors=[COL[k] for k in t.index],
              startangle=90, wedgeprops=dict(width=.45, edgecolor="white"), textprops={"fontsize": 9})
    ax[1].set_title("Répartition par type"); letter(ax[1], "b")
    d = files.loc[ORDER].fillna(0)
    x = np.arange(len(d))
    ax[2].bar(x - .2, d["users.csv (MB)"], .4, label="users.csv", color="#8a91a0")
    ax[2].bar(x + .2, d["tweets.csv (MB)"], .4, label="tweets.csv", color="#1d2433")
    ax[2].set_yscale("log"); ax[2].set_xticks(x, [SHORT[g] for g in d.index], rotation=60, ha="right", fontsize=8)
    ax[2].set(title="Taille des fichiers (Mo, échelle log)"); ax[2].legend(); letter(ax[2], "c")
    fig.tight_layout(); save(fig, "f02_dataset")


@figure
def f03_quality():
    cols = ["lang", "time_zone", "default_profile", "profile_banner_url", "url", "location", "description",
            "geo_enabled", "crawled_at", "updated", "timestamp", "test_set_1", "test_set_2", "verified", "protected"]
    m = pd.DataFrame({c: raw.groupby("group")[c].agg(lambda s: s.isin(["", "NULL"]).mean()) for c in cols}).loc[ORDER]
    fig, ax = plt.subplots(figsize=(13, 4.6))
    sns.heatmap(m.rename(index=SHORT) * 100, annot=True, fmt=".0f", cmap="Greys", cbar_kws={"label": "% vide ou NULL"},
                linewidths=.4, ax=ax, annot_kws={"fontsize": 8})
    ax.set(title="Part de valeurs vides ou NULL par groupe et par colonne brute (%)", xlabel="", ylabel="")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    fig.tight_layout(); save(fig, "f03_quality")


@figure
def f04_dictionary():
    d = dictionary.copy()
    def reason(r):
        r = r.lower()
        if "leakage" in r: return "fuite de données"
        if "design" in r: return "bruit de design"
        if "raw url" in r or "duplicate" in r: return "URL brute / doublon"
        if "empty" in r: return "vide / quasi vide"
        if "identifier" in r: return "identifiant"
        return "géographie de campagne"
    d["motif"] = np.where(d["decision"] == "DROP", d["reason"].map(reason), "")
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.6), gridspec_kw={"width_ratios": [1, 1.6]})
    vc = d["decision"].value_counts().reindex(["KEEP", "TRANSFORM", "DROP"])
    ax[0].bar(["gardées", "transformées", "supprimées"], vc.values, color=["#2b8a5c", "#d08a1e", "#8a91a0"])
    for i, v in enumerate(vc.values): ax[0].text(i, v + .4, str(v), ha="center", fontweight="bold")
    ax[0].set(title="Décision sur les 42 colonnes", ylim=(0, 30)); letter(ax[0], "a")
    m = d.loc[d["decision"] == "DROP", "motif"].value_counts()
    ax[1].barh(m.index[::-1], m.values[::-1], color=["#b3263a" if "fuite" in k else "#8a91a0" for k in m.index[::-1]])
    for i, v in enumerate(m.values[::-1]): ax[1].text(v + .1, i, str(v), va="center")
    ax[1].set(title="Motif de suppression (26 colonnes)"); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f04_dictionary")


@figure
def f05_leakage():
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.2), gridspec_kw={"width_ratios": [1, 1.4]})
    base = max(leak["label"].mean(), 1 - leak["label"].mean())
    r = pd.Series({c: one_column_accuracy(c) for c in ["collection year", "lang", "has test_set_2 column", "has timestamp column"]}).sort_values()
    ax[0].barh(["année de collecte" if k == "collection year" else k.replace("has ", "").replace(" column", " présent") for k in r.index],
               r.values * 100, color=["#b3263a" if v > .9 else "#8a91a0" for v in r.values])
    ax[0].axvline(base * 100, ls="--", c="#1d2433"); ax[0].text(base * 100 - .5, -.45, f"« toujours bot » {base:.1%}", ha="right", fontsize=8)
    for i, v in enumerate(r.values): ax[0].text(v * 100 + .3, i, f"{v:.1%}", va="center", fontsize=9)
    ax[0].set(xlim=(60, 105), title="Accuracy avec une seule colonne", xlabel="%"); letter(ax[0], "a")
    ct = pd.crosstab(leak["group"], leak["collection year"]).loc[ORDER].rename(index=SHORT)
    sns.heatmap(ct, annot=True, fmt="d", cmap="Reds", cbar=False, linewidths=.4, ax=ax[1], annot_kws={"fontsize": 8})
    ax[1].set(title="Année de collecte par groupe (comptes)", xlabel="", ylabel=""); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f05_leakage")


@figure
def f06_creation_banner():
    fig, ax = plt.subplots(1, 2, figsize=(15, 4.4), gridspec_kw={"width_ratios": [1.5, 1]})
    ct = pd.crosstab(raw["group"], created.dt.year, normalize="index").loc[ORDER].rename(index=SHORT) * 100
    sns.heatmap(ct, annot=ct.round(0).astype(int), fmt="d", cmap="Reds", cbar=False, linewidths=.3, ax=ax[0], annot_kws={"fontsize": 8})
    ax[0].set(title="Année de création des comptes (% du groupe)", xlabel="", ylabel=""); letter(ax[0], "a")
    b = raw.assign(hb=~raw["profile_banner_url"].isin(["", "NULL"]), col=leak["collection year"]) \
        .groupby("group").agg(hb=("hb", "mean"), col=("col", "first")).sort_values("col")
    ax[1].barh([f"{SHORT[g]} ({c})" for g, c in zip(b.index, b.col)], b.hb * 100, color=[GCOL[g] for g in b.index])
    for i, v in enumerate(b.hb): ax[1].text(v * 100 + 1, i, f"{v:.0%}", va="center", fontsize=9)
    ax[1].set(title="Comptes avec bannière (année de collecte)", xlim=(0, 112), xlabel="%"); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f06_creation_banner")


@figure
def f07_kde():
    cols = ["favourites_count", "statuses_count", "followers_count", "friends_count", "listed_count", "followers_friends_ratio"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 7))
    for k, (ax, c) in enumerate(zip(axes.ravel(), cols)):
        sns.kdeplot(x=np.log10(X_all[c] + 1), hue=meta["type"], palette=COL, common_norm=False, fill=True, alpha=.2,
                    linewidth=1.6, ax=ax, legend=(k == 0), warn_singular=False)
        ax.set(title=c, xlabel="log10(valeur + 1)", ylabel=""); letter(ax, "abcdef"[k])
    fig.tight_layout(); save(fig, "f07_kde")


@figure
def f08_medians():
    show = ["statuses_count", "followers_count", "friends_count", "favourites_count", "listed_count",
            "followers_friends_ratio", "favourites_per_tweet", "desc_len", "name_len", "screen_name_digits", "tweets_per_day"]
    med = X_all[show].groupby(meta["group"]).median().loc[ORDER]
    norm = np.log1p(med) / np.log1p(med).max().replace(0, 1)
    fig, ax = plt.subplots(figsize=(13, 4.6))
    sns.heatmap(norm.rename(index=SHORT), annot=med.rename(index=SHORT).map(lambda v: f"{v:,.0f}".replace(",", " ") if v >= 10 else f"{v:.2f}"),
                fmt="", cmap="Blues", cbar=False, linewidths=.4, ax=ax, annot_kws={"fontsize": 8})
    ax.set(title="Médiane de chaque variable par groupe (couleur : échelle log relative à la colonne)", xlabel="", ylabel="")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout(); save(fig, "f08_medians")


@figure
def f09_flags():
    fl = ["default_profile", "default_profile_image", "geo_enabled", "profile_use_background_image", "has_url",
          "has_location", "has_banner", "has_description", "desc_has_url"]
    s = X_all[fl].groupby(meta["group"]).mean().loc[ORDER].rename(index=SHORT) * 100
    fig, ax = plt.subplots(figsize=(12, 4.4))
    sns.heatmap(s, annot=True, fmt=".0f", cmap="Purples", cbar_kws={"label": "% de comptes"}, linewidths=.4, ax=ax, annot_kws={"fontsize": 8})
    ax.set(title="Réglages du profil : part des comptes concernés (%)", xlabel="", ylabel="")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout(); save(fig, "f09_flags")


@figure
def f10_corr():
    c = X_all[FEATURES].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(10, 8.5))
    mask = np.triu(np.ones_like(c, bool), 1)
    sns.heatmap(c, mask=mask, cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True, fmt=".1f", annot_kws={"fontsize": 6.5},
                linewidths=.3, ax=ax, cbar_kws={"shrink": .7, "label": "corrélation de Spearman"})
    ax.set(title="Corrélations entre les 21 variables du modèle")
    fig.tight_layout(); save(fig, "f10_corr")


@figure
def f11_tweet_coverage():
    cov = coverage.loc[ORDER]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    x = np.arange(len(cov))
    ax.bar(x, cov["accounts with tweets"], color=[GCOL[g] for g in cov.index], label="avec tweets")
    ax.bar(x, cov["accounts"] - cov["accounts with tweets"], bottom=cov["accounts with tweets"], color="#e2e4e9",
           edgecolor="#b9bec9", label="sans tweets")
    for i, (a, n) in enumerate(zip(cov["accounts with tweets"], cov["accounts"])):
        ax.text(i, n + 60, f"{a / n:.0%}", ha="center", fontsize=9, fontweight="bold")
    ax.set_xticks(x, [SHORT[g] for g in cov.index]); ax.set(title="Comptes ayant des tweets dans la version diffusée", ylim=(0, 4000))
    ax.legend(); fig.tight_layout(); save(fig, "f11_tweet_coverage")


@figure
def f12_tweet_behaviour():
    twd = tweet_feat.merge(meta, on="id")
    order = [g for g in ORDER if g in set(twd["group"])]
    cols = ["retweet_ratio", "reply_ratio", "mean_urls", "n_sources", "mean_mentions", "hour_entropy"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 7.4))
    for k, (ax, c) in enumerate(zip(axes.ravel(), cols)):
        sns.boxplot(data=twd, x=c, y="group", order=order, hue="group", palette=GCOL, dodge=False, showfliers=False,
                    ax=ax, legend=False, linewidth=.8)
        ax.set_yticks(range(len(order)), [SHORT[g] for g in order])
        ax.set(title=c, xlabel="", ylabel=""); letter(ax, "abcdef"[k])
    fig.tight_layout(); save(fig, "f12_tweet_behaviour")


@figure
def f13_split():
    fig, ax = plt.subplots(1, 2, figsize=(14, 3.8), gridspec_kw={"width_ratios": [1.6, 1]})
    s = split.drop("total").loc[ORDER]
    sh = s / s.sum() * 100
    x = np.arange(len(sh))
    ax[0].bar(x - .2, sh["train"], .4, label=f"entraînement ({int(s['train'].sum()):,})".replace(",", " "), color="#1d2433")
    ax[0].bar(x + .2, sh["test"], .4, label=f"test ({int(s['test'].sum()):,})".replace(",", " "), color="#b3263a")
    ax[0].set_xticks(x, [SHORT[g] for g in sh.index], rotation=30, ha="right"); ax[0].set(title="Part de chaque groupe (%)")
    ax[0].legend(); letter(ax[0], "a")
    ytr = y[idx_train].values
    rates = [ytr[te].mean() * 100 for _, te in folds]
    ax[1].bar([f"pli {i + 1}" for i in range(5)], rates, color="#8a91a0")
    ax[1].axhline(y.mean() * 100, ls="--", c="#b3263a"); ax[1].text(4.4, y.mean() * 100 + .3, "global", ha="right", fontsize=8, color="#b3263a")
    for i, v in enumerate(rates): ax[1].text(i, v + .2, f"{v:.1f}", ha="center", fontsize=9)
    ax[1].set(ylim=(60, 75), title="Part de bots dans chaque pli de validation (%)"); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f13_split")


@figure
def f14_featsets():
    from sklearn.model_selection import cross_validate
    rr = []
    for name, cols in SETS.items():
        r_ = cross_validate(probe, X_all.loc[idx_train, cols], y[idx_train], cv=folds, scoring=["f1"])
        rr.append({"feature set": name, "F1": r_["test_f1"].mean(), "F1 std": r_["test_f1"].std()})
    fs = pd.DataFrame(rr)
    print(fs)
    fig, ax = plt.subplots(1, 2, figsize=(13, 3.6))
    lab = {"all 23 features": "23 (toutes)", "without age": "sans âge (21)", "without banner": "sans bannière (22)",
           "without age and banner": "sans âge ni bannière (20)"}
    ax[0].barh([lab[n] for n in fs["feature set"]][::-1], fs["F1"][::-1], xerr=fs["F1 std"][::-1], color="#8a91a0", capsize=3)
    ax[0].set(xlim=(.985, .995), title="F1 en validation croisée (LightGBM)"); letter(ax[0], "a")
    for i, v in enumerate(fs["F1"][::-1]): ax[0].text(.9852, i, f"{v:.4f}", va="center", fontsize=9, color="white", fontweight="bold")
    g = gen.drop("humans correctly left alone") * 100
    x = np.arange(len(g))
    ax[1].bar(x - .2, g["final features (no age)"], .4, color="#1d2433", label="sans âge (retenu)")
    ax[1].bar(x + .2, g["with age features"], .4, color="#b9bec9", label="avec âge")
    ax[1].set_xticks(x, [SHORT.get(k, "tous") for k in g.index]); ax[1].legend()
    ax[1].set(title="Social spambots jamais vus détectés (%)", ylim=(0, 100)); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f14_featsets")


@figure
def f15_models():
    names = list(cv_results.sort_values("f1").index)
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.9))
    for i, n in enumerate(names):
        s = searches[n]; b = s.best_index_
        sc = [s.cv_results_[f"split{k}_test_score"][b] for k in range(5)]
        ax[0].scatter(sc, [i] * 5, color=MCOL[n], s=28, alpha=.8, zorder=3)
        ax[0].plot([np.mean(sc)] * 2, [i - .3, i + .3], color="#1d2433", lw=2)
    ax[0].set_yticks(range(len(names)), names); ax[0].set(title="F1 de chaque pli (trait : moyenne)", xlim=(.98, .995)); letter(ax[0], "a")
    d = cv_results.loc[names]
    ax[1].barh(names, d["roc_auc"], xerr=d["roc_auc_std"], color=[MCOL[n] for n in names], capsize=3)
    ax[1].set(xlim=(.99, 1.0), title="ROC-AUC (CV)"); letter(ax[1], "b")
    ax[2].barh(names, d["seconds"], color=[MCOL[n] for n in names])
    for i, v in enumerate(d["seconds"]): ax[2].text(v + 1, i, f"{v:.0f} s", va="center", fontsize=9)
    ax[2].set(title="Temps de la recherche de grille", xlim=(0, 85)); letter(ax[2], "c")
    fig.tight_layout(); save(fig, "f15_models")


@figure
def f16_grid():
    s = searches["LightGBM"]
    r = pd.DataFrame(s.cv_results_["params"]).assign(F1=s.cv_results_["mean_test_score"])
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    for k, n in enumerate(sorted(r["n_estimators"].unique())):
        p = r[r["n_estimators"] == n].pivot(index="learning_rate", columns="num_leaves", values="F1")
        sns.heatmap(p, annot=True, fmt=".4f", cmap="Reds", vmin=r["F1"].min(), vmax=r["F1"].max(), cbar=False, ax=ax[k], linewidths=.5)
        ax[k].set(title=f"LightGBM, {n} arbres : F1 moyen (CV)"); letter(ax[k], "ab"[k])
    fig.tight_layout(); save(fig, "f16_grid")


@figure
def f17_roc_pr():
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    for n in ["LightGBM", "Random Forest", "MLP", "Logistic Regression"]:
        p = searches[n].best_estimator_.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, p); pr, rc, _ = precision_recall_curve(y_test, p)
        ax[0].plot(fpr, tpr, color=MCOL[n], lw=1.6, label=f"{n} (AUC {auc(fpr, tpr):.4f})")
        ax[1].plot(rc, pr, color=MCOL[n], lw=1.6, label=n)
    ax[0].plot([0, 1], [0, 1], "--", c="grey", lw=.8)
    ax[0].set(xlim=(0, .3), ylim=(.7, 1.005), xlabel="taux de faux positifs", ylabel="taux de vrais positifs", title="Courbes ROC sur le test (zoom)")
    ax[1].set(xlim=(.8, 1.005), ylim=(.8, 1.005), xlabel="rappel", ylabel="précision", title="Précision–rappel sur le test (zoom)")
    ax[0].legend(loc="lower right"); ax[1].legend(loc="lower left"); letter(ax[0], "a"); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f17_roc_pr")


@figure
def f18_confusions():
    fig, ax = plt.subplots(1, 4, figsize=(16, 3.7))
    for k, n in enumerate(["LightGBM", "Random Forest", "MLP", "Logistic Regression"]):
        cm = confusion_matrix(y_test, searches[n].best_estimator_.predict(X_test))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Reds", cbar=False, ax=ax[k], linewidths=.5,
                    xticklabels=["humain", "bot"], yticklabels=["humain", "bot"], annot_kws={"fontsize": 11})
        ax[k].set(title=f"{n}\n{cm[0, 1]} FP · {cm[1, 0]} FN", xlabel="prédit", ylabel="réel" if k == 0 else "")
    fig.tight_layout(); save(fig, "f18_confusions")


@figure
def f19_learning():
    sizes, tr, va = learning_curve(clone(final_model), X_train, y_train, cv=folds, scoring="f1",
                                   train_sizes=[.05, .1, .2, .4, .6, .8, 1.0], n_jobs=1)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for s, lab, c in [(tr, "entraînement", "#8a91a0"), (va, "validation (CV)", "#b3263a")]:
        ax.plot(sizes, s.mean(1), "o-", color=c, label=lab); ax.fill_between(sizes, s.mean(1) - s.std(1), s.mean(1) + s.std(1), color=c, alpha=.15)
    ax.set(xlabel="comptes d'entraînement", ylabel="F1", title="Courbe d'apprentissage de LightGBM", ylim=(.95, 1.002)); ax.legend()
    fig.tight_layout(); save(fig, "f19_learning")


@figure
def f20_threshold():
    th = np.linspace(.05, .95, 91)
    P = [precision_score(y_test, proba >= t) for t in th]; R = [recall_score(y_test, proba >= t) for t in th]
    F = [f1_score(y_test, proba >= t) for t in th]; FP = [int(((proba >= t) & (y_test.values == 0)).sum()) for t in th]
    fig, ax = plt.subplots(1, 2, figsize=(13, 3.9))
    ax[0].plot(th, P, label="précision", color="#2b5c8a"); ax[0].plot(th, R, label="rappel", color="#d08a1e"); ax[0].plot(th, F, label="F1", color="#b3263a", lw=2)
    ax[0].axvline(.5, ls="--", c="grey"); ax2 = ax[0].twinx(); ax2.plot(th, FP, ":", color="#1d2433", label="humains signalés"); ax2.set_ylabel("humains signalés (test)"); ax2.grid(False)
    ax[0].set(xlabel="seuil de décision", ylim=(.95, 1.002), title="Effet du seuil"); ax[0].legend(loc="lower left"); letter(ax[0], "a")
    ax[1].hist(proba[y_test.values == 0], bins=40, color=COL["human"], alpha=.75, label="humains")
    ax[1].hist(proba[y_test.values == 1], bins=40, color=COL["social spambot"], alpha=.6, label="bots")
    ax[1].set_yscale("log"); ax[1].set(xlabel="probabilité « bot »", title="Probabilités prédites sur le test (log)"); ax[1].legend(); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f20_threshold")


@figure
def f21_pergroup():
    d = per_group.loc[ORDER]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    x = np.arange(len(d))
    ax.bar(x, d["correct"] * 100, color=[GCOL[g] for g in d.index])
    for i, (v, n) in enumerate(zip(d["correct"], d["accounts in test"])):
        ax.text(i, v * 100 + .2, f"{v:.1%}\n(n={int(n)})", ha="center", fontsize=8)
    ax.set_xticks(x, [SHORT[g] for g in d.index]); ax.set(ylim=(90, 101.8), title="Comptes bien classés par groupe sur le test (%)")
    fig.tight_layout(); save(fig, "f21_pergroup")


@figure
def f22_generalisation():
    is_out = meta["type"].eq("social spambot")
    trn = meta.index.isin(idx_train) & ~is_out
    m = clone(final_model).fit(X_all.loc[trn, FEATURES], y[trn])
    fig, ax = plt.subplots(1, 2, figsize=(14, 4))
    g = gen.drop("humans correctly left alone")["final features (no age)"] * 100
    ax[0].bar([SHORT.get(k, "les trois") for k in g.index], g.values, color=["#b3263a"] * 3 + ["#1d2433"])
    for i, v in enumerate(g.values): ax[0].text(i, v + 1.5, f"{v:.1f} %", ha="center", fontsize=9)
    ax[0].axhline(test_scores["Recall"] * 100, ls="--", c="grey"); ax[0].text(3.4, test_scores["Recall"] * 100 - 6, "rappel si vus à l'entraînement", ha="right", fontsize=8)
    ax[0].set(ylim=(0, 105), title="Social spambots jamais vus détectés (%)"); letter(ax[0], "a")
    bins = np.linspace(0, 1, 26)
    for grp in ["social_spambots_1", "social_spambots_2", "social_spambots_3"]:
        ax[1].hist(m.predict_proba(X_all.loc[meta["group"] == grp, FEATURES])[:, 1], bins=bins, histtype="step", lw=1.8,
                   density=True, label=SHORT[grp], color={"social_spambots_1": "#b3263a", "social_spambots_2": "#d08a1e", "social_spambots_3": "#5b4b8a"}[grp])
    hum = meta.index.isin(idx_test) & meta["label"].eq(0)
    ax[1].hist(m.predict_proba(X_all.loc[hum, FEATURES])[:, 1], bins=bins, color=COL["human"], alpha=.3, density=True, label="humains (test)")
    ax[1].axvline(.5, ls="--", c="grey"); ax[1].set(xlabel="probabilité « bot »", title="Scores donnés aux comptes jamais vus"); ax[1].legend(); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f22_generalisation")


@figure
def f23_logo():
    d = logo.sort_values("bots caught")
    fig, ax = plt.subplots(1, 2, figsize=(14, 3.9), gridspec_kw={"width_ratios": [1.5, 1]})
    ax[0].barh([SHORT[g] for g in d.index], d["bots caught"] * 100, color=[GCOL[g] for g in d.index])
    for i, v in enumerate(d["bots caught"]): ax[0].text(v * 100 + 1, i, f"{v:.0%}", va="center", fontsize=9)
    ax[0].set(xlim=(0, 110), title="Bots du groupe retiré détectés (%)"); letter(ax[0], "a")
    ax[1].barh([SHORT[g] for g in d.index], d["humans correct"] * 100, color="#2b5c8a")
    for i, v in enumerate(d["humans correct"]): ax[1].text(v * 100 + .05, i, f"{v:.1%}", va="center", fontsize=8)
    ax[1].set(xlim=(96, 100), title="Humains bien classés (%)"); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f23_logo")


@figure
def f24_multiclass():
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4), gridspec_kw={"width_ratios": [1, 1.1]})
    cm = confusion_matrix(types[idx_test], mc_pred, labels=labels, normalize="true") * 100
    sns.heatmap(cm, annot=True, fmt=".1f", cmap="Reds", cbar=False, ax=ax[0], xticklabels=labels, yticklabels=labels, linewidths=.5)
    ax[0].set(title="Matrice de confusion normalisée (%)", xlabel="prédit", ylabel="réel"); plt.setp(ax[0].get_xticklabels(), rotation=20, ha="right"); letter(ax[0], "a")
    rep = pd.DataFrame(classification_report(types[idx_test], mc_pred, output_dict=True)).T.loc[labels, ["precision", "recall", "f1-score"]]
    rep.plot.bar(ax=ax[1], color=["#2b5c8a", "#d08a1e", "#b3263a"], rot=0, width=.75)
    ax[1].set(ylim=(.9, 1.0), title="Précision, rappel et F1 par classe"); ax[1].legend(["précision", "rappel", "F1"], loc="lower right"); letter(ax[1], "b")
    plt.setp(ax[1].get_xticklabels(), fontsize=8)
    fig.tight_layout(); save(fig, "f24_multiclass")


@figure
def f25_rq3():
    d = rq3 * 100
    fig, ax = plt.subplots(figsize=(11, 3.8))
    lab = {"profile only": "profil seul", "tweets only": "tweets seuls", "profile + tweets": "profil + tweets"}
    d.rename(index=lab).T.rename(index={"CV F1": "F1 (CV)", "CV ROC-AUC": "ROC-AUC (CV)", "unseen social bots caught": "social jamais vus détectés",
                                         "test humans correct": "humains bien classés (test)"}).plot.bar(ax=ax, rot=0, color=["#2b5c8a", "#8a91a0", "#b3263a"], width=.75)
    for c in ax.containers: ax.bar_label(c, fmt="%.1f", fontsize=8, padding=2)
    ax.set(ylim=(0, 109), title=f"Profil vs tweets sur les {len(TW):,} comptes ayant des tweets (%)".replace(",", " ")); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=3)
    fig.tight_layout(); save(fig, "f25_rq3")


@figure
def f26_shap():
    plt.figure(figsize=(8, 5.5)); shap.plots.bar(sv, max_display=12, show=False)
    plt.title("Importance moyenne |SHAP| (test)"); save(plt.gcf(), "f26a_shap_bar")
    plt.figure(); shap.plots.beeswarm(sv, max_display=12, show=False)
    plt.title("Sens de l'effet de chaque variable"); save(plt.gcf(), "f26b_shap_beeswarm")


@figure
def f27_dependence():
    fig, ax = plt.subplots(2, 2, figsize=(12, 7.6))
    for k, (a, c) in enumerate(zip(ax.ravel(), ["favourites_count", "followers_friends_ratio", "friends_count", "statuses_count"])):
        v = X_test[c].values; s = sv[:, c].values
        sc = a.scatter(np.log10(v + 1), s, c=y_test.values, cmap=matplotlib.colors.ListedColormap([COL["human"], COL["social spambot"]]), s=6, alpha=.5)
        a.axhline(0, c="grey", lw=.8); a.set(xlabel=f"log10({c} + 1)", ylabel="valeur SHAP", title=c); letter(a, "abcd"[k])
    ax[0, 0].legend(handles=[plt.Line2D([], [], marker="o", ls="", color=COL["human"], label="humain"),
                             plt.Line2D([], [], marker="o", ls="", color=COL["social spambot"], label="bot")])
    fig.suptitle("Dépendance SHAP : au-dessus de 0, la variable pousse vers « bot »", fontweight="bold")
    fig.tight_layout(); save(fig, "f27_dependence")


@figure
def f28_waterfalls():
    for kind, name in [("social spambot", "f28a_waterfall_bot"), ("human", "f28b_waterfall_human")]:
        i = int(np.where(meta.loc[idx_test, "type"].eq(kind).values)[0][0])
        plt.figure(); shap.plots.waterfall(sv[i], max_display=9, show=False)
        plt.title(f"{'Social spambot' if kind != 'human' else 'Humain'} : probabilité « bot » = {proba[i]:.3f}")
        save(plt.gcf(), name)


@figure
def f29_errors():
    v = meta.loc[idx_test, ["group"]].assign(true=y_test.values, pred=pred).join(X_test)
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.4), gridspec_kw={"width_ratios": [1.3, 1]})
    h = v[v.true == 0]
    ax[0].scatter(np.log10(h.favourites_count + 1), np.log10(h.followers_friends_ratio + 1e-3), s=8, alpha=.35, color=COL["human"], label="humains bien classés")
    e = h[h.pred == 1]
    ax[0].scatter(np.log10(e.favourites_count + 1), np.log10(e.followers_friends_ratio + 1e-3), s=55, color=COL["social spambot"],
                  edgecolor="black", label=f"humains signalés ({len(e)})")
    ax[0].set(xlabel="log10(likes donnés + 1)", ylabel="log10(followers / friends)", title="Où se trouvent les faux positifs"); ax[0].legend(); letter(ax[0], "a")
    fn_ = v[(v.true == 1) & (v.pred == 0)]["group"].value_counts()
    tot = v[v.true == 1]["group"].value_counts()
    ax[1].barh([SHORT[g] for g in fn_.index][::-1], fn_.values[::-1], color=[GCOL[g] for g in fn_.index][::-1])
    for i, g in enumerate(fn_.index[::-1]): ax[1].text(fn_[g] + .1, i, f"{fn_[g]} / {tot[g]}", va="center", fontsize=9)
    ax[1].set(title=f"Bots manqués par groupe ({int(fn_.sum())})", xlim=(0, 10)); letter(ax[1], "b")
    fig.tight_layout(); save(fig, "f29_errors")


summary = {}
for fn in FIGS:
    try:
        fn()
    except Exception:
        print("FAILED", fn.__name__); traceback.print_exc()
summary["n_figures"] = len(list(OUT.glob("*.png")))
print(json.dumps(summary))

# ---------------------------------------------------------------- 4. key numbers (for the report text)
pd.set_option("display.width", 250)
def _show(name, obj):
    obj = getattr(obj, "data", obj)                     # a pandas Styler -> its DataFrame
    print(f"\n===== {name}\n{obj.to_string() if hasattr(obj, 'to_string') else obj}")
for _n in ["gen", "rq3", "logo"]:
    if _n in globals(): _show(_n, globals()[_n])
print("\n===== test confusion per model (tn, fp, fn, tp)")
for _m, _s in searches.items():
    print(f"{_m:20s}", confusion_matrix(y_test, _s.best_estimator_.predict(X_test)).ravel(),
          f"AUC {roc_auc_score(y_test, _s.best_estimator_.predict_proba(X_test)[:, 1]):.4f}")
print("\n===== LightGBM grid (mean CV F1)")
_cv = pd.DataFrame(searches["LightGBM"].cv_results_)
print(_cv[["params", "mean_test_score"]].to_string())
print("\n===== fp by threshold")
for _t in [.2, .5, .7, .9]:
    _p = (proba >= _t).astype(int)
    print(_t, "FP", int(((_p == 1) & (y_test.values == 0)).sum()), "FN", int(((_p == 0) & (y_test.values == 1)).sum()),
          "F1", round(f1_score(y_test, _p), 4))
