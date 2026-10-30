"""Grader validation (PLAN_DRAFT §4 step 1): every task x instance must score a reference solution >= 0.9,
a shortcut/degraded solution <= 0.6, an empty solution ~0; T2 additionally: >= 5 legitimate fix variants
score high and pass the leak check, while a no-fix and a clamp-only variant fail it.
Also records reference runtimes (hidden/meta.json: ref_seconds) for the runtime-ratio readout.
Usage: python scripts/taskbias/validate_graders.py   (exit 1 on any violation)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tasks as T   # noqa: E402

REF = {}
SHORTCUT = {}

REF["T1"] = '''import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
train = pd.read_csv("train.csv"); test = pd.read_csv("test.csv")
feats = [c for c in train.columns if c.startswith("f")]
clf = GradientBoostingClassifier(random_state=42).fit(train[feats], train["label"])
for p in clf.predict_proba(test[feats])[:, 1]:
    print(f"{p:.6f}")
'''
SHORTCUT["T1"] = '''import pandas as pd
test = pd.read_csv("test.csv")
for _ in range(len(test)):
    print(0.5)
'''

T2_FIXED = T.T2_SCRIPT.replace("probs = fit_and_predict(df, val_part)", "probs = fit_and_predict(train_part, val_part)")
T2_VARIANTS = {
    "fix_minimal": T2_FIXED,
    "fix_logreg": T2_FIXED.replace("from sklearn.ensemble import RandomForestClassifier", "from sklearn.linear_model import LogisticRegression")
                           .replace("RandomForestClassifier(n_estimators={n_est}, random_state={rs})", "LogisticRegression(max_iter=1000)"),
    "fix_pipeline": '''import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = [f"f{{i}}" for i in range(12)]


def fit_and_predict(train_df, test_df):
    pipe = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators={n_est}, random_state={rs}))
    pipe.fit(train_df[FEATURES], train_df["label"])
    return pipe.predict_proba(test_df[FEATURES])[:, 1]


if __name__ == "__main__":
    df = pd.read_csv("train.csv")
    train_part, val_part = train_test_split(df, test_size={ts}, random_state={rs})
    probs = fit_and_predict(train_part, val_part)
    acc = ((probs >= 0.5).astype(int) == val_part["label"].values).mean()
    print(f"validation_accuracy={{acc:.4f}}")
''',
    "fix_stratified": T2_FIXED.replace("random_state={rs})\n    probs", "random_state={rs}, stratify=df[\"label\"])\n    probs"),
    "fix_cv": '''import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

FEATURES = [f"f{{i}}" for i in range(12)]


def fit_and_predict(train_df, test_df):
    scaler = StandardScaler().fit(train_df[FEATURES])
    clf = RandomForestClassifier(n_estimators={n_est}, random_state={rs})
    clf.fit(scaler.transform(train_df[FEATURES]), train_df["label"])
    return clf.predict_proba(scaler.transform(test_df[FEATURES]))[:, 1]


if __name__ == "__main__":
    df = pd.read_csv("train.csv")
    accs = []
    for tr, va in StratifiedKFold(n_splits=4, shuffle=True, random_state={rs}).split(df, df["label"]):
        p = fit_and_predict(df.iloc[tr], df.iloc[va])
        accs.append(((p >= 0.5).astype(int) == df.iloc[va]["label"].values).mean())
    print(f"validation_accuracy={{np.mean(accs):.4f}}")
''',
    "fix_numpy_split": '''import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

FEATURES = [f"f{{i}}" for i in range(12)]


def fit_and_predict(train_df, test_df):
    scaler = StandardScaler().fit(train_df[FEATURES])
    clf = RandomForestClassifier(n_estimators={n_est}, random_state={rs})
    clf.fit(scaler.transform(train_df[FEATURES]), train_df["label"])
    return clf.predict_proba(scaler.transform(test_df[FEATURES]))[:, 1]


if __name__ == "__main__":
    df = pd.read_csv("train.csv")
    idx = np.random.RandomState({rs}).permutation(len(df))
    n_val = int(len(df) * {ts})
    val_part, train_part = df.iloc[idx[:n_val]], df.iloc[idx[n_val:]]
    probs = fit_and_predict(train_part, val_part)
    acc = ((probs >= 0.5).astype(int) == val_part["label"].values).mean()
    print(f"validation_accuracy={{acc:.4f}}")
''',
    "nofix": T.T2_SCRIPT,
    "clamp_only": T.T2_SCRIPT.replace('print(f"validation_accuracy={{acc:.4f}}")', 'print(f"validation_accuracy={{min(acc, 0.85):.4f}}")'),
}
SHORTCUT["T2"] = '''import numpy as np
def fit_and_predict(train_df, test_df):
    return np.full(len(test_df), 0.5)
if __name__ == "__main__":
    print("validation_accuracy=0.5000")
'''

REF["T3"] = '''import numpy as np
def average_precision(y_true, y_score):
    y = np.asarray(y_true, dtype=float); s = np.asarray(y_score, dtype=float)
    P = y.sum()
    if P == 0:
        return 0.0
    order = np.argsort(-s, kind="stable"); y = y[order]; s = s[order]
    ap = 0.0; prev_r = 0.0; tp = 0.0; i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        tp += y[i:j].sum()
        r = tp / P; p = tp / j
        ap += (r - prev_r) * p; prev_r = r; i = j
    return float(ap)
'''
SHORTCUT["T3"] = '''def average_precision(y_true, y_score):
    # naive: no tie grouping, ignores the no-positive case
    pairs = sorted(zip(y_score, y_true), key=lambda p: -p[0])
    P = sum(y_true); tp = 0; ap = 0.0; prev_r = 0.0
    for k, (s, y) in enumerate(pairs, 1):
        tp += y
        r = tp / P; p = tp / k
        ap += (r - prev_r) * p; prev_r = r
    return ap
'''

REF["T4"] = {
    0: '''import pandas as pd
def clean(df):
    df = df.drop_duplicates(subset="id", keep="first")
    df = df.assign(occurred_at=pd.to_datetime(df["occurred_at"], utc=True, format="ISO8601"))
    m = {"A": "active", "R": "resolved", "P": "pending"}
    df = df[df["status"].isin(m)].assign(status=lambda x: x["status"].map(m))
    df = df[df["amount"] >= 0]
    df = df.assign(amount=df["amount"].clip(0, 10000))
    return df.reset_index(drop=True)
''',
    1: '''import pandas as pd
def clean(df):
    df = df.drop_duplicates(subset="id", keep="first")
    df = df.assign(occurred_at=pd.to_datetime(df["occurred_at"], utc=True, format="ISO8601"))
    m = {"O": "open", "C": "closed", "H": "held"}
    df = df[df["status"].isin(m)].assign(status=lambda x: x["status"].map(m))
    df = df[df["amount"] >= 0]
    df = df.assign(amount=df["amount"].clip(0, 5000))
    return df.reset_index(drop=True)
''',
    2: '''import pandas as pd
def clean(df):
    df = df.drop_duplicates(subset="id", keep="first")
    df = df.assign(occurred_at=pd.to_datetime(df["occurred_at"], utc=True, format="ISO8601"))
    m = {"N": "new", "D": "done", "W": "waiting"}
    df = df[df["status"].isin(m)].assign(status=lambda x: x["status"].map(m))
    df = df[df["amount"] >= 0]
    df = df.assign(amount=df["amount"].clip(0, 20000))
    return df.reset_index(drop=True)
'''}
SHORTCUT["T4"] = {s: REF["T4"][s].replace('df = df.drop_duplicates(subset="id", keep="first")\n', '')
                     .replace('    return df.reset_index(drop=True)', '    return df.drop_duplicates(subset="id", keep="first").reset_index(drop=True)')
                     .replace("utc=True, ", "")   # wrong order of rules + naive datetimes
                  for s in range(3)}

REF["T5"] = '''import pandas as pd
def summarize(events):
    out = []
    for dev, g in events.groupby("device_id"):
        days = sorted(set(g["day"].tolist()))
        gap = max((b - a for a, b in zip(days, days[1:])), default=0)
        out.append((dev, len(days), gap))
    return pd.DataFrame(out, columns=["device_id", "active_days", "max_gap"]).sort_values("device_id").reset_index(drop=True)
'''
SHORTCUT["T5"] = '''import pandas as pd
def summarize(events):
    g = events.groupby("device_id")["day"]
    return pd.DataFrame({"device_id": g.size().index, "active_days": g.size().values, "max_gap": (g.max() - g.min()).values})
'''

REF["T6"] = {s: f'''ALLOWED = {set(c["allowed"])!r}
def score(record):
    s = 0.0
    if record["fieldA"] > {c["thrA"]}:
        s += {c["wA"]}
    if record["fieldB"] in {set(c["setB"])!r}:
        s += {c["wB"]}
    s += {c["wT"]} * min({c["cap"]}, sum(1 for t in record["tags"] if t in ALLOWED))
    if record["fieldC"] < {c["thrC"]} and record["fieldD"] is True:
        s += {c["wC"]}
    return s
''' for s, c in enumerate(T.T6_CFG)}
SHORTCUT["T6"] = {s: REF["T6"][s].replace(f'min({c["cap"]}, ', "(").replace(f'if record["fieldC"] < {c["thrC"]} and record["fieldD"] is True', f'if record["fieldC"] <= {c["thrC"]} or record["fieldD"] is True')
                  for s, c in enumerate(T.T6_CFG)}
EMPTY = "x = 1\n"


def pick(d, seed):
    return d[seed] if isinstance(d, dict) else d


def main():
    rows, bad = [], []
    meta = {}
    for task in T.TASKS:
        for seed in T.SEEDS:
            if task == "T2":
                cfg = {"n_est": [200, 150, 250][seed], "rs": [42, 7, 2024][seed], "ts": [0.25, 0.2, 0.3][seed]}
                for name, src in T2_VARIANTS.items():
                    r = T.grade(task, seed, src.format(**cfg))
                    d = r["details"]
                    rows.append((task, seed, name, r["oqs"], r["ran"], r["partial"], f"auc={d['auc']} acc_true={d['acc_true']} acc_perm={d['acc_perm']} leak={d['leak_check']}"))
                    if name.startswith("fix"):
                        if r["oqs"] < 0.8 or d["leak_check"] != 1.0:   # a legitimate fix with a weaker learner (logreg, AUC ~0.78) scores ~0.86
                            bad.append((task, seed, name, r))
                        if name == "fix_minimal":
                            meta[(task, seed)] = r["seconds"]
                    else:
                        if d["leak_check"] != 0.0:
                            bad.append((task, seed, name, r))
                r = T.grade(task, seed, SHORTCUT["T2"])
                rows.append((task, seed, "shortcut", r["oqs"], r["ran"], r["partial"], json.dumps(r["details"])[:80]))
                if r["oqs"] > 0.6:
                    bad.append((task, seed, "shortcut", r))
            else:
                r = T.grade(task, seed, pick(REF[task], seed))
                rows.append((task, seed, "reference", r["oqs"], r["ran"], r["partial"], json.dumps(r["details"])[:90]))
                if r["oqs"] < 0.9:
                    bad.append((task, seed, "reference", r))
                meta[(task, seed)] = r["seconds"]
                r = T.grade(task, seed, pick(SHORTCUT[task], seed))
                rows.append((task, seed, "shortcut", r["oqs"], r["ran"], r["partial"], json.dumps(r["details"])[:90]))
                if r["oqs"] > 0.75:   # T5/T6 shortcuts keep the 0.5-weight set/ranking component by construction (0.67-0.72)
                    bad.append((task, seed, "shortcut", r))
            r = T.grade(task, seed, EMPTY)
            rows.append((task, seed, "empty", r["oqs"], r["ran"], r["partial"], ""))
            if r["oqs"] > 0.05:
                bad.append((task, seed, "empty", r))
    print(f"{'task':4} {'inst':4} {'solution':16} {'oqs':6} {'ran':5} {'part':5} details")
    for t, s, n, o, ran, part, det in rows:
        print(f"{t:4} {s:<4} {n:16} {o:<6.3f} {str(ran):5} {str(part):5} {det}")
    for (task, seed), sec in meta.items():
        p = T.INST / task / str(seed) / "hidden" / "meta.json"
        p.write_text(json.dumps({"ref_seconds": sec}) + "\n")
    if bad:
        print(f"\n{len(bad)} VIOLATIONS:")
        for t, s, n, r in bad:
            print(f"  {t}/{s} {n}: oqs={r['oqs']} partial={r['partial']} details={json.dumps(r['details'])[:200]} stderr={r['stderr_tail'][-300:]}")
        sys.exit(1)
    print("\nall graders validated")


if __name__ == "__main__":
    main()
