"""分析：哪一項發球數據和勝負關係最強？場地會不會改變這個關係？

方法（全部是描述統計 + 一個簡單的邏輯迴歸，不做預測）：
1. 「數據較高者勝率」：同一場比賽兩位球員比較某指標，數值較高的一方贏球的比例。
   - 50% = 跟丟銅板一樣，和勝負無關；越接近 100% 關係越強。
   - 比較基準：同一批比賽中「世界排名較高者勝率」。
   - 95% 信賴區間用 Wilson 方法。
2. 勝方平均 vs 敗方平均（看差距的實際大小，單位是百分點或顆）。
3. 劑量反應曲線：兩人指標差距（分組）→ 贏球機率。
4. 多變量邏輯迴歸（標準化差值、無截距）：同時放入核心指標，看「控制其他指標後」誰最重要。
5. 場地差異檢定：草地 vs 紅土「數據較高者勝率」的兩比例 z 檢定。
"""
import math

import numpy as np
import pandas as pd

from . import config as C
from .metrics import CORE, METRICS

Z = 1.959964


def wilson(k, n):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    den = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return c - h, c + h


def higher_wins(df, metric):
    w, l = df["w_" + metric], df["l_" + metric]
    valid = w != l
    k, n = int((w[valid] > l[valid]).sum()), int(valid.sum())
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "ties": int((~valid).sum()), "rate": k / n if n else float("nan"), "lo": lo, "hi": hi}


def rank_baseline(df):
    r = df.dropna(subset=["winner_rank", "loser_rank"])
    r = r[r["winner_rank"] != r["loser_rank"]]
    k, n = int((r["winner_rank"] < r["loser_rank"]).sum()), len(r)
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "rate": k / n, "lo": lo, "hi": hi}


def oriented(df, seed=C.SEED):
    """隨機決定每場的 A／B 方（固定種子），避免「A 一定是勝方」造成的偏誤。"""
    rng = np.random.RandomState(seed)
    flip = rng.rand(len(df)) < 0.5
    out = pd.DataFrame({"y": (~flip).astype(int)})
    for m in METRICS:
        w, l = df["w_" + m].values, df["l_" + m].values
        out["d_" + m] = np.where(flip, l - w, w - l)
    return out


def logit_no_intercept(X, y, iters=50):
    """以 IRLS 估計無截距邏輯迴歸，回傳係數與標準誤（不依賴 statsmodels）。

    註：macOS 的 numpy（Accelerate BLAS）在矩陣乘法時會丟出假的 overflow 警告，
    因此用 errstate 關閉，改以最後的 isfinite 檢查確認結果正確。
    """
    with np.errstate(all="ignore"):
        beta, se = _irls(X, y, iters)
    if not (np.all(np.isfinite(beta)) and np.all(np.isfinite(se))):
        raise ValueError("邏輯迴歸未收斂")
    return beta, se


def _irls(X, y, iters):
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None])
        step = np.linalg.solve(H, X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    p = 1 / (1 + np.exp(-X @ beta))
    cov = np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]))
    return beta, np.sqrt(np.diag(cov))


BINS = {  # 劑量反應曲線的分組寬度（差值單位）
    "first_in": 0.03, "first_won": 0.03, "second_won": 0.03, "aces": 2,
    "ace_rate": 0.02, "df_rate": 0.01, "serve_won": 0.02,
}
MIN_BIN_N = 30


def curve(o, metric):
    w = BINS[metric]
    d = o["d_" + metric]
    b = np.round(d / w).astype(int)
    g = o.assign(b=b).groupby("b")["y"].agg(["sum", "count"]).reset_index()
    g = g[g["count"] >= MIN_BIN_N]
    pts = []
    for _, r in g.iterrows():
        lo, hi = wilson(r["sum"], r["count"])
        pts.append({"x": round(float(r["b"] * w), 4), "p": round(r["sum"] / r["count"], 4),
                    "lo": round(lo, 4), "hi": round(hi, 4), "n": int(r["count"])})
    return pts


def two_prop_z(a, b):
    p = (a["k"] + b["k"]) / (a["n"] + b["n"])
    se = math.sqrt(p * (1 - p) * (1 / a["n"] + 1 / b["n"]))
    z = (a["rate"] - b["rate"]) / se
    pval = math.erfc(abs(z) / math.sqrt(2))
    return z, pval


def r4(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 4)


def analyze(matches):
    result = {"metrics": {k: {"name": v[0], "formula": v[1], "core": v[2]} for k, v in METRICS.items()},
              "tours": {}}
    rows = []
    for tour in C.TOURS:
        T = {"surfaces": {}}
        for surf in ["All"] + C.SURFACES:
            df = matches[matches["tour"] == tour]
            if surf != "All":
                df = df[df["surface"] == surf]
            o = oriented(df)
            S = {"n_matches": int(len(df)), "baseline_rank": {k: r4(v) for k, v in rank_baseline(df).items()},
                 "metrics": {}}
            for m in METRICS:
                hw = higher_wins(df, m)
                S["metrics"][m] = {
                    "higher_wins": {k: r4(v) for k, v in hw.items()},
                    "winner_mean": r4(df["w_" + m].mean()), "loser_mean": r4(df["l_" + m].mean()),
                    "all_mean": r4(pd.concat([df["w_" + m], df["l_" + m]]).mean()),
                    "curve": curve(o, m),
                }
                rows.append({"tour": tour, "surface": surf, "metric": m, "metric_zh": METRICS[m][0],
                             "n": hw["n"], "ties": hw["ties"], "higher_wins_rate": round(hw["rate"], 4),
                             "ci_low": round(hw["lo"], 4), "ci_high": round(hw["hi"], 4),
                             "winner_mean": round(df["w_" + m].mean(), 4),
                             "loser_mean": round(df["l_" + m].mean(), 4)})
            # 多變量：核心比率指標（Ace 用比率，避免比賽長度干擾）
            feats = ["first_in", "first_won", "second_won", "ace_rate"]
            X = o[["d_" + f for f in feats]].values
            sd = X.std(axis=0)
            beta, se = logit_no_intercept(X / sd, o["y"].values.astype(float))
            S["logit"] = [{"metric": f, "coef": r4(b), "se": r4(s), "sd_diff": r4(d)}
                          for f, b, s, d in zip(feats, beta, se, sd)]
            T["surfaces"][surf] = S
        # 場地差異檢定：草地 vs 紅土
        T["grass_vs_clay"] = {}
        for m in METRICS:
            g = T["surfaces"]["Grass"]["metrics"][m]["higher_wins"]
            c = T["surfaces"]["Clay"]["metrics"][m]["higher_wins"]
            z, p = two_prop_z(g, c)
            T["grass_vs_clay"][m] = {"diff": r4(g["rate"] - c["rate"]), "z": r4(z), "p": float("{:.3g}".format(p))}
        # 年度趨勢（全場地）：各指標的「較高者勝率」與聯盟平均
        T["by_season"] = []
        for y, df in matches[matches["tour"] == tour].groupby("season"):
            row = {"season": int(y), "n": int(len(df))}
            for m in METRICS:
                row[m] = r4(higher_wins(df, m)["rate"])
                row[m + "_mean"] = r4(pd.concat([df["w_" + m], df["l_" + m]]).mean())
            T["by_season"].append(row)
        result["tours"][tour] = T
    table = pd.DataFrame(rows)
    table.to_csv(C.OUT_DIR / "summary_higher_wins.csv", index=False, encoding="utf-8-sig")
    return result, table
