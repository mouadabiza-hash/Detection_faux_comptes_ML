"""Demo app: enter a Twitter-style profile, get a bot probability and the reasons behind it.

Run from the project folder:  streamlit run app/streamlit_app.py
"""
import json
import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from features import build_profile_features  # noqa: E402

st.set_page_config(page_title="Fake account detector", layout="wide")


@st.cache_resource
def load():
    model = joblib.load(ROOT / "models" / "best_model.joblib")
    info = json.loads((ROOT / "models" / "best_model.json").read_text())
    core = model[-1] if hasattr(model, "steps") else model
    explainer = shap.TreeExplainer(model) if not hasattr(model, "steps") else None
    return model, info, explainer


model, info, explainer = load()

# Example profiles (invented values, shaped like the medians of each group in the notebook)
EXAMPLES = {
    "Typical human": dict(statuses_count=6600, followers_count=340, friends_count=320, favourites_count=1300, listed_count=2,
                          default_profile=False, default_profile_image=False, geo_enabled=True, profile_use_background_image=True,
                          url="https://example.com", location="Fès", banner=True, description="Student, coffee and football.",
                          name="Salma B.", screen_name="salma_b"),
    "Social-spambot-like": dict(statuses_count=140, followers_count=230, friends_count=310, favourites_count=0, listed_count=0,
                                default_profile=False, default_profile_image=False, geo_enabled=False, profile_use_background_image=True,
                                url="", location="Roma", banner=False, description="Amo la musica e la buona cucina",
                                name="Giulia Rossi", screen_name="giuliarossi84"),
    "Traditional-spambot-like": dict(statuses_count=16, followers_count=200, friends_count=950, favourites_count=0, listed_count=1,
                                     default_profile=False, default_profile_image=False, geo_enabled=False, profile_use_background_image=True,
                                     url="http://best-deals.example", location="", banner=False,
                                     description="Make money online! Best deals every day", name="Best Deals", screen_name="bestdeals2009"),
}

st.title("Fake account detector")
st.caption(f"Model: {info['model']} trained on 8 groups of Cresci-2017 · test F1 {info['test']['F1']:.4f} · "
           f"ROC-AUC {info['test']['ROC-AUC']:.4f}. Academic demo: the data dates from 2009–2016.")

choice = st.radio("Start from an example (invented values)", list(EXAMPLES), horizontal=True)
ex = EXAMPLES[choice]

with st.form("profile"):
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Activity")
        statuses = st.number_input("Tweets posted", 0, value=ex["statuses_count"])
        followers = st.number_input("Followers", 0, value=ex["followers_count"])
        friends = st.number_input("Accounts followed", 0, value=ex["friends_count"])
        likes = st.number_input("Likes given", 0, value=ex["favourites_count"])
        listed = st.number_input("Lists the account is on", 0, value=ex["listed_count"])
    with c2:
        st.subheader("Profile")
        name = st.text_input("Display name", ex["name"])
        handle = st.text_input("@handle (without @)", ex["screen_name"])
        desc = st.text_area("Bio", ex["description"])
        url = st.text_input("Website", ex["url"])
        location = st.text_input("Location", ex["location"])
    with c3:
        st.subheader("Settings")
        banner = st.checkbox("Has a banner image", ex["banner"])
        default_profile = st.checkbox("Default theme never changed", ex["default_profile"])
        default_image = st.checkbox("Default avatar", ex["default_profile_image"])
        geo = st.checkbox("Geolocation on", ex["geo_enabled"])
        bg = st.checkbox("Uses a background image", ex["profile_use_background_image"])
    go = st.form_submit_button("Analyse this account", type="primary")

raw = pd.DataFrame([{
    "statuses_count": str(statuses), "followers_count": str(followers), "friends_count": str(friends),
    "favourites_count": str(likes), "listed_count": str(listed), "name": name, "screen_name": handle,
    "description": desc, "url": url, "location": location, "profile_banner_url": "x" if banner else "",
    "default_profile": "1" if default_profile else "", "default_profile_image": "1" if default_image else "",
    "geo_enabled": "1" if geo else "", "profile_use_background_image": "1" if bg else "", "created_at": "",
}])
X = build_profile_features(raw)[info["features"]]
p = float(model.predict_proba(X)[0, 1])

left, right = st.columns([1, 2])
with left:
    verdict = "Likely a fake account" if p >= info["threshold"] else "Likely a genuine account"
    st.metric("Probability of being a bot", f"{p:.1%}")
    (st.error if p >= info["threshold"] else st.success)(verdict)
    st.caption("Decision threshold: 50%. A high score is a reason to look closer, never a proof.")
with right:
    st.subheader("Why? The features that pushed this score")
    if explainer is not None:
        sv = explainer(X)
        if sv.values.ndim == 3:
            sv = sv[:, :, 1]
        fig = plt.figure(figsize=(7, 4))
        shap.plots.waterfall(sv[0], max_display=8, show=False)
        st.pyplot(plt.gcf(), clear_figure=True)
        st.caption("Red bars push towards 'bot', blue bars towards 'human'. Values are in the model's log-odds.")
    else:
        st.info("Explanations are shown for tree models (LightGBM, Random Forest).")

with st.expander("Features computed for this account"):
    st.dataframe(X.T.rename(columns={0: "value"}))
