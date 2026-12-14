"""球員層級分析：世界排名前 50 名的發球數據（網頁 ⑥）。

一場比賽拆成兩列（勝方一列、敗方一列），每列是「某位球員在某場比賽的發球原始次數」。
- 排名分組：依「比賽當週」的世界排名分成 前 10／11–50／51–100／100 名以外，
  把同組所有場次的原始次數加總後，用 metrics.compute 換算比率（加總後再除，不是平均比率）。
- 球員比較表：只收球員「排名前 50 名時」打的場次，該期間至少 PLAYER_MIN_MATCHES 場才列入。

期間：2015–2025 全部、2023–2025 近三年、單一球季。單一球季只提供「全部場地」，
因為依場地再拆後，多數球員每季只剩個位數場次。
"""
import numpy as np
import pandas as pd

from . import config as C
from .metrics import METRICS, compute

RAW = ["ace", "df", "svpt", "1stIn", "1stWon", "2ndWon"]
PLAYER_FIELDS = ["name", "n", "wins", "rank_med", "rank_best"] + list(METRICS)


def long_table(matches):
    """一場比賽 → 兩列（球員視角）。"""
    keep = ["tour", "season", "surface", "match_key"]
    sides = []
    for side, opp, won in (("w", "l", 1), ("l", "w", 0)):
        who = "winner" if side == "w" else "loser"
        d = matches[keep].copy()
        d["player_id"] = matches[who + "_id"].astype("Int64").astype(str)
        d["name"] = matches[who + "_name"]
        d["rank"] = matches[who + "_rank"]
        d["won"] = won
        for c in RAW:
            d[c] = matches[side + "_" + c]
        sides.append(d)
    return pd.concat(sides, ignore_index=True)


def pooled(df):
    """加總原始次數後換算比率；Ace 數改成「每場平均」。"""
    s = df[RAW].sum()
    m = compute(s["ace"], s["df"], s["svpt"], s["1stIn"], s["1stWon"], s["2ndWon"])
    m["aces"] = s["ace"] / len(df)
    return {k: round(float(v), 4) for k, v in m.items()}


def rank_group(rank):
    for lo, hi, label in C.RANK_GROUPS:
        if lo <= rank <= hi:
            return label
    return None


def periods():
    out = [("all", "{}–{}".format(C.YEARS[0], C.YEARS[-1]), C.YEARS),
           ("recent", "{}–{}（近三年）".format(C.RECENT_YEARS[0], C.RECENT_YEARS[-1]), C.RECENT_YEARS)]
    out += [(str(y), "{} 球季".format(y), [y]) for y in C.YEARS]
    return out


def build(matches):
    L = long_table(matches)
    L["group"] = L["rank"].map(lambda r: rank_group(r) if pd.notna(r) else None)
    result = {"groups": [g[2] for g in C.RANK_GROUPS], "fields": PLAYER_FIELDS, "top_n": C.TOP_N,
              "min_matches": C.PLAYER_MIN_MATCHES, "periods": [], "tours": {}}
    for key, label, years in periods():
        result["periods"].append({"key": key, "label": label, "multi": len(years) > 1})
    rows_csv = []
    for tour in C.TOURS:
        T = {"by_group": {}, "players": {}, "unranked": {}}
        for key, label, years in periods():
            surfaces = ["All"] + (C.SURFACES if len(years) > 1 else [])
            T["by_group"][key], T["players"][key], T["unranked"][key] = {}, {}, {}
            for surf in surfaces:
                d = L[(L["tour"] == tour) & (L["season"].isin(years))]
                if surf != "All":
                    d = d[d["surface"] == surf]
                T["unranked"][key][surf] = int(d["group"].isna().sum())
                G = []
                for g in result["groups"] + ["全部球員"]:
                    gd = d if g == "全部球員" else d[d["group"] == g]
                    G.append(dict(group=g, n=int(len(gd)), players=int(gd["player_id"].nunique()),
                                  win_rate=round(float(gd["won"].mean()), 4), **pooled(gd)))
                T["by_group"][key][surf] = G
                top = d[d["rank"] <= C.TOP_N]
                P = []
                for pid, pd_ in top.groupby("player_id"):
                    if len(pd_) < C.PLAYER_MIN_MATCHES:
                        continue
                    m = pooled(pd_)
                    row = [pd_["name"].iloc[-1], int(len(pd_)), int(pd_["won"].sum()),
                           int(np.median(pd_["rank"])), int(pd_["rank"].min())] + [m[k] for k in METRICS]
                    P.append(row)
                    rows_csv.append([tour, key, surf] + row)
                P.sort(key=lambda r: -r[PLAYER_FIELDS.index("first_won")])
                T["players"][key][surf] = P
        result["tours"][tour] = T
    pd.DataFrame(rows_csv, columns=["tour", "period", "surface"] + PLAYER_FIELDS).to_csv(
        C.OUT_DIR / "players_top50.csv", index=False, encoding="utf-8-sig")
    return result, L
