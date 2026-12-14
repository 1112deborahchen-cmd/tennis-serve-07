"""讀取原始 CSV → 篩選 → 計算雙方指標，輸出一場一列的乾淨資料。

每一個篩選步驟都記錄「剩下幾場、刪掉幾場、為什麼」，寫進 outputs/cleaning_log.csv。
"""
import re

import pandas as pd

from . import config as C
from .metrics import METRICS, compute

RAW_COLS = ["ace", "df", "svpt", "1stIn", "1stWon", "2ndWon", "SvGms", "bpSaved", "bpFaced"]


def count_games(score):
    """由比分算總局數；搶十（[10-8] 形式）不算局、搶七括號內的分數也不算。"""
    s = re.sub(r"\[[^\]]*\]|\(\d+\)", "", str(score))
    return sum(int(a) + int(b) for a, b in re.findall(r"(\d+)-(\d+)", s))


def load_raw(tour):
    frames = []
    for y in C.YEARS:
        df = pd.read_csv(C.RAW_DIR / "{}_matches_{}.csv".format(tour, y), low_memory=False)
        df["season"] = y
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["tour"] = tour
    df["match_key"] = df["tourney_id"].astype(str) + "-" + df["match_num"].astype(str)
    return df


def clean(tour):
    df = load_raw(tour)
    log = [(tour, "原始資料", len(df), 0, "{}–{} 年 {} 個檔案".format(C.YEARS[0], C.YEARS[-1], len(C.YEARS)))]

    def step(mask, reason):
        nonlocal df
        before = len(df)
        df = df[mask].copy()
        log.append((tour, reason, len(df), before - len(df), ""))

    # 1. 場地名稱大小寫不一致（WTA 有 'clay'）→ 統一成首字大寫
    df["surface"] = df["surface"].astype(str).str.strip().str.title()
    # 2. 只留巡迴賽正賽等級
    step(df["tourney_level"].isin(C.TOUR_LEVELS[tour]), "排除非巡迴賽等級（Davis/BJK Cup、奧運、ITF）")
    step(~df["tourney_name"].astype(str).str.contains("Laver Cup"), "排除 Laver Cup（不計積分的表演性團體賽）")
    # 3. 只留三種主要場地
    step(df["surface"].isin(C.SURFACES), "排除地毯與場地缺漏")
    # 4. 排除退賽、棄權、取消資格（比賽沒打完，技術統計不完整）
    unfinished = df["score"].astype(str).str.contains(r"RET|W/O|DEF|Def|unfinished", regex=True)
    step(~unfinished, "排除退賽／棄權（RET、W/O、DEF）")
    # 5. 缺技術統計
    need = ["w_" + c for c in RAW_COLS[:6]] + ["l_" + c for c in RAW_COLS[:6]]
    step(df[need].notna().all(axis=1), "排除缺發球技術統計")
    # 6. 發球分過少（資料異常）或分母為 0
    ok = ((df["w_svpt"] >= C.MIN_SERVE_POINTS) & (df["l_svpt"] >= C.MIN_SERVE_POINTS)
          & (df["w_1stIn"] > 0) & (df["l_1stIn"] > 0)
          & (df["w_svpt"] > df["w_1stIn"]) & (df["l_svpt"] > df["l_1stIn"]))
    step(ok, "排除發球分 < {} 或分母為 0".format(C.MIN_SERVE_POINTS))
    # 7. 邏輯不可能的次數（得分 > 發球數）
    sane = ((df["w_1stWon"] <= df["w_1stIn"]) & (df["l_1stWon"] <= df["l_1stIn"])
            & (df["w_2ndWon"] <= df["w_svpt"] - df["w_1stIn"]) & (df["l_2ndWon"] <= df["l_svpt"] - df["l_1stIn"])
            & (df["w_1stIn"] <= df["w_svpt"]) & (df["l_1stIn"] <= df["l_svpt"]))
    for side in ("w", "l"):
        sane &= df[side + "_df"] <= df[side + "_svpt"] - df[side + "_1stIn"]          # 雙誤只會發生在二發
        sane &= df[side + "_ace"] <= df[side + "_1stWon"] + df[side + "_2ndWon"]       # Ace 一定是得分
    step(sane, "排除邏輯不可能的次數（得分 > 發球數、雙誤 > 二發數、Ace > 得分）")
    # 8. 發球分與比分不符：每局至少 4 分，平均約 6.4 分；超過 12 分代表次數被重複累加
    per_game = (df["w_svpt"] + df["l_svpt"]) / df["score"].map(count_games)
    step(per_game.between(4, 12), "排除發球分與比分局數不符（每局平均 < 4 或 > 12 分）")
    # 9. 重複比賽
    step(~df.duplicated(["match_key"]), "排除重複的比賽編號")

    for side in ("w", "l"):
        m = compute(df[side + "_ace"], df[side + "_df"], df[side + "_svpt"],
                    df[side + "_1stIn"], df[side + "_1stWon"], df[side + "_2ndWon"])
        for k in METRICS:
            df["{}_{}".format(side, k)] = m[k]

    keep = (["tour", "season", "match_key", "tourney_id", "tourney_name", "tourney_level", "tourney_date",
             "surface", "round", "best_of", "score", "winner_id", "loser_id", "winner_name", "loser_name",
             "winner_rank", "loser_rank"]
            + ["w_" + c for c in RAW_COLS] + ["l_" + c for c in RAW_COLS]
            + ["w_" + k for k in METRICS] + ["l_" + k for k in METRICS])
    return df[keep].reset_index(drop=True), log


def build_all():
    frames, logs = [], []
    for tour in C.TOURS:
        df, log = clean(tour)
        frames.append(df)
        logs.extend(log)
    matches = pd.concat(frames, ignore_index=True)
    log_df = pd.DataFrame(logs, columns=["tour", "step", "rows_after", "rows_removed", "note"])
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    log_df.to_csv(C.OUT_DIR / "cleaning_log.csv", index=False, encoding="utf-8-sig")
    matches.to_csv(C.OUT_DIR / "matches_clean.csv.gz", index=False, compression="gzip")
    return matches, log_df
