"""ML core: one honest end-to-end classical pipeline + the two traps everyone hits.

Dataset is generated with a fixed seed (fully reproducible, no downloads):
make_classification -> train/test split -> Pipeline(scaler+logistic) -> metrics.
Traps demonstrated LIVE: (1) leakage — fitting the scaler on all data before splitting
changes the scaler's means; (2) overfit — a deep tree memorizes train, test lags.
Run: .venv/bin/python ML/ml_pipeline.py
"""
from __future__ import annotations

import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


def make_data():
    X, y = make_classification(n_samples=600, n_features=8, n_informative=5,
                               n_redundant=2, weights=[0.7, 0.3], random_state=42)
    print(f"[ml] dataset X={X.shape} positives={int(y.sum())} ({y.mean():.0%})")
    return X, y


def honest_pipeline(X, y):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    pipe = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000))])
    pipe.fit(Xtr, ytr)
    pred = pipe.predict(Xte)
    print(f"[ml] honest pipeline test accuracy={accuracy_score(yte, pred):.3f}")
    print(classification_report(yte, pred, digits=3))
    return pipe


def leakage_demo(X, y):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    honest = StandardScaler().fit(Xtr)
    leaky = StandardScaler().fit(X)  # WRONG: test rows influenced the scaler
    print(f"[ml] leakage: honest scaler mean[0]={honest.mean_[0]:.4f} "
          f"vs leaky mean[0]={leaky.mean_[0]:.4f} — test data leaked into training prep")


def overfit_demo(X, y):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    tree = DecisionTreeClassifier(random_state=42).fit(Xtr, ytr)  # no depth limit
    print(f"[ml] deep tree train acc={accuracy_score(ytr, tree.predict(Xtr)):.3f} "
          f"test acc={accuracy_score(yte, tree.predict(Xte)):.3f}  <- gap = memorization")


if __name__ == "__main__":
    X, y = make_data()
    honest_pipeline(X, y)
    leakage_demo(X, y)
    overfit_demo(X, y)
    print("[ml] L3 note: numpy-by-hand (notebook) vs sklearn pipeline vs LLM call — "
          "classical ML wins when the pattern is tabular and stable; LLMs win on messy text tasks.")
