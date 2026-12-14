"""Profile features for fake account detection (Cresci-2017).

Shared by the notebook and the Streamlit demo, so both compute features the same way.
Input: profile rows read from users.csv with every column as text (dtype=str, keep_default_na=False).
"""
import numpy as np
import pandas as pd

# All accounts are measured against the same date, so age never depends on when a group was collected.
REFERENCE_DATE = pd.Timestamp("2016-01-01", tz="UTC")

COUNT_COLS = ["statuses_count", "followers_count", "friends_count", "favourites_count", "listed_count"]
FLAG_COLS = ["default_profile", "default_profile_image", "geo_enabled", "profile_use_background_image"]
AGE_FEATURES = ["account_age_days", "tweets_per_day"]


def _text(raw, col):
    """A text column, with the dataset's missing markers ("" / "NULL" / NaN) turned into ""."""
    if col not in raw:
        return pd.Series("", index=raw.index)
    s = raw[col].fillna("").astype(str)
    return s.where(~s.isin(["NULL", "nan", "None"]), "")


def _flag(raw, col):
    """Yes/no columns are written "1" or "True" for yes; anything else (empty, NULL, 0) means no."""
    return _text(raw, col).str.strip().str.lower().isin(["1", "true", "1.0"]).astype(int)


def parse_created_at(s):
    """created_at comes in three formats depending on the group:
    'Tue Jun 11 11:20:35 +0000 2013' (Twitter API), epoch milliseconds '1183552203000L'
    (traditional_spambots_1) or a plain timestamp '2013-06-11 13:20:35'."""
    s = s.fillna("").astype(str).str.strip()
    a = pd.to_datetime(s, format="%a %b %d %H:%M:%S %z %Y", errors="coerce", utc=True)
    ms = pd.to_numeric(s.str.rstrip("L"), errors="coerce")
    b = pd.to_datetime(ms.where(ms > 1e11), unit="ms", errors="coerce", utc=True)
    rest = s.where(a.isna() & b.isna() & (s != ""))
    c = pd.to_datetime(rest, errors="coerce", utc=True, format="mixed")
    return a.fillna(b).fillna(c)


def build_profile_features(raw):
    """Turn raw profile columns into the numeric features used by the models."""
    f = pd.DataFrame(index=raw.index)
    for c in COUNT_COLS:
        f[c] = pd.to_numeric(_text(raw, c), errors="coerce").fillna(0).clip(lower=0)
    for c in FLAG_COLS:
        f[c] = _flag(raw, c)

    desc, name, handle = _text(raw, "description"), _text(raw, "name"), _text(raw, "screen_name")
    f["has_url"] = (_text(raw, "url").str.strip() != "").astype(int)
    f["has_location"] = (_text(raw, "location").str.strip() != "").astype(int)
    f["has_banner"] = (_text(raw, "profile_banner_url").str.strip() != "").astype(int)
    f["has_description"] = (desc.str.strip() != "").astype(int)
    f["desc_len"] = desc.str.len()
    f["desc_has_url"] = desc.str.contains(r"http|www\.", case=False, regex=True).astype(int)
    f["name_len"] = name.str.len()
    f["screen_name_len"] = handle.str.len()
    f["screen_name_digits"] = handle.str.count(r"\d")

    created = parse_created_at(_text(raw, "created_at"))
    age = (REFERENCE_DATE - created).dt.days
    f["account_age_days"] = age.clip(lower=0).fillna(age.median() if age.notna().any() else 0)
    f["tweets_per_day"] = f["statuses_count"] / (f["account_age_days"] + 1)
    f["followers_friends_ratio"] = f["followers_count"] / (f["friends_count"] + 1)
    f["favourites_per_tweet"] = f["favourites_count"] / (f["statuses_count"] + 1)
    f["listed_per_1k_followers"] = 1000 * f["listed_count"] / (f["followers_count"] + 1)
    return f.astype(float)


PROFILE_FEATURES = list(build_profile_features(pd.DataFrame({"id": ["0"]})).columns)
