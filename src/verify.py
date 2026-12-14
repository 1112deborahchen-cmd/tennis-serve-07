"""四步查證（數量／抽樣 10 筆／極端值／缺漏）＋ 公式手算核對。

產出：
- outputs/verification_report.md      ← 自動檢查結果（可貼進 docs/04_查證紀錄.md）
- outputs/verification_sample10.csv   ← 抽樣 10 場，右側留空欄給人工到 ATP/WTA 官網核對
程式自己能確認的項目用 assert；需要人看官網的項目明確標示「待人工核對」。
"""
from fractions import Fraction

import numpy as np
import pandas as pd

from . import config as C
from .clean import load_raw
from .metrics import METRICS, compute

# 手算案例：2023 溫布頓男單決賽 Alcaraz d. Djokovic（match_key 2023-540-226）
HAND_CHECK_KEY = ("atp", "2023-540-226")


def hand_check(matches):
    tour, key = HAND_CHECK_KEY
    r = matches[(matches["tour"] == tour) & (matches["match_key"] == key)].iloc[0]
    lines = ["### 公式手算核對：{} {} {} vs {}".format(r["season"], r["tourney_name"], r["winner_name"], r["loser_name"]),
             "", "以分數（Fraction）獨立重算，與 metrics.py 的結果比對，誤差須 < 1e-12。", "",
             "| 球員 | 指標 | 公式（代入原始次數） | 手算 | 程式 | 一致 |", "|---|---|---|---|---|---|"]
    for side, name in (("w", r["winner_name"]), ("l", r["loser_name"])):
        a, d, sv, fi, fw, sw = (int(r[side + "_" + c]) for c in ["ace", "df", "svpt", "1stIn", "1stWon", "2ndWon"])
        hand = {
            "first_in": (Fraction(fi, sv), "{} ÷ {}".format(fi, sv)),
            "first_won": (Fraction(fw, fi), "{} ÷ {}".format(fw, fi)),
            "second_won": (Fraction(sw, sv - fi), "{} ÷ ({} − {})".format(sw, sv, fi)),
            "aces": (Fraction(a), "{}".format(a)),
            "ace_rate": (Fraction(a, sv), "{} ÷ {}".format(a, sv)),
            "df_rate": (Fraction(d, sv), "{} ÷ {}".format(d, sv)),
            "serve_won": (Fraction(fw + sw, sv), "({} + {}) ÷ {}".format(fw, sw, sv)),
        }
        prog = compute(a, d, sv, fi, fw, sw)
        for k, (frac, expr) in hand.items():
            ok = abs(float(frac) - prog[k]) < 1e-12 and abs(float(r[side + "_" + k]) - prog[k]) < 1e-12
            assert ok, "公式不一致：" + k
            lines.append("| {} | {} | {} | {:.4f} | {:.4f} | ✅ |".format(name, METRICS[k][0], expr, float(frac), prog[k]))
    return lines


# 球員層級手算案例：2023 年 Novak Djokovic（ATP，排名前 50 時的全部場次）
PLAYER_CHECK = ("atp", "2023", "Novak Djokovic")


def players_check(matches, players):
    """⑥ 球員層級：(a) 分組場次加總 = 2 × 比賽數；(b) 一位球員一季的加總比率用 Fraction 手算。"""
    lines = ["## ⑤ 球員層級（網頁 ⑥）查證", ""]
    for tour in C.TOURS:
        g = players["tours"][tour]["by_group"]["all"]["All"]
        ranked = sum(r["n"] for r in g if r["group"] != "全部球員")
        unranked = players["tours"][tour]["unranked"]["all"]["All"]
        total = int((matches["tour"] == tour).sum()) * 2
        assert ranked + unranked == total == g[-1]["n"], (tour, ranked, unranked, total)
        lines.append("- {}：四個排名組場次 {:,} ＋ 無排名 {:,} ＝ {:,} ＝ 2 × 比賽數 ✅".format(
            tour.upper(), ranked, unranked, total))
    tour, period, name = PLAYER_CHECK
    m = matches[(matches["tour"] == tour) & (matches["season"] == int(period))]
    sums = {c: 0 for c in ["ace", "df", "svpt", "1stIn", "1stWon", "2ndWon"]}
    n = wins = 0
    for side, who, won in (("w", "winner", 1), ("l", "loser", 0)):
        d = m[(m[who + "_name"] == name) & (m[who + "_rank"] <= C.TOP_N)]
        n += len(d)
        wins += won * len(d)
        for c in sums:
            sums[c] += int(d[side + "_" + c].sum())
    hand = {"first_in": Fraction(sums["1stIn"], sums["svpt"]),
            "first_won": Fraction(sums["1stWon"], sums["1stIn"]),
            "second_won": Fraction(sums["2ndWon"], sums["svpt"] - sums["1stIn"]),
            "aces": Fraction(sums["ace"], n),
            "ace_rate": Fraction(sums["ace"], sums["svpt"]),
            "df_rate": Fraction(sums["df"], sums["svpt"]),
            "serve_won": Fraction(sums["1stWon"] + sums["2ndWon"], sums["svpt"])}
    F = players["fields"]
    row = [r for r in players["tours"][tour]["players"][period]["All"] if r[0] == name][0]
    assert row[F.index("n")] == n and row[F.index("wins")] == wins, (row, n, wins)
    lines += ["", "{} {} 年（排名前 {} 時的 {} 場，{} 勝）：原始次數加總後以分數重算，與網頁資料比對（四捨五入到 4 位）。".format(
        name, period, C.TOP_N, n, wins), "",
        "| 指標 | 加總後代入 | 手算 | 網頁資料 | 一致 |", "|---|---|---|---|---|"]
    v = dict(a=sums["ace"], d=sums["df"], sv=sums["svpt"], fi=sums["1stIn"], fw=sums["1stWon"], sw=sums["2ndWon"], n=n)
    expr = {"first_in": "{fi} ÷ {sv}", "first_won": "{fw} ÷ {fi}", "second_won": "{sw} ÷ ({sv} − {fi})",
            "aces": "{a} ÷ {n} 場", "ace_rate": "{a} ÷ {sv}", "df_rate": "{d} ÷ {sv}", "serve_won": "({fw} + {sw}) ÷ {sv}"}
    for k, frac in hand.items():
        got = row[F.index(k)]
        assert abs(round(float(frac), 4) - got) < 1e-9, (k, float(frac), got)
        lines.append("| {} | {} | {:.4f} | {:.4f} | ✅ |".format(METRICS[k][0], expr[k].format(**v), float(frac), got))
    return lines + [""]


def main(matches, players=None):
    out = ["# 自動查證報告", "",
           "資料：{} @ `{}`，{}–{} 年".format(C.MIRROR_REPO, C.MIRROR_COMMIT[:7], C.YEARS[0], C.YEARS[-1]), ""]

    # ① 數量檢查
    out += ["## ① 數量檢查", ""]
    for tour in C.TOURS:
        raw = load_raw(tour)
        g = raw[raw["tourney_level"] == "G"].groupby("season").size()
        expect = {y: (381 if y == 2020 else 508) for y in C.YEARS}  # 2020 溫布頓停辦 → 3 個大滿貫
        bad = {y: int(g.get(y, 0)) for y in C.YEARS if int(g.get(y, 0)) != expect[y]}
        out.append("- {}：大滿貫單打每年應有 127 場 × 4 = 508 場（2020 年溫布頓停辦為 381 場）→ {}".format(
            tour.upper(), "全部相符 ✅" if not bad else "不符：{}".format(bad)))
        assert not bad, bad
    n = matches.groupby(["tour", "surface"]).size().unstack()
    out += ["", "清洗後場數（依場地）：", "", "| 巡迴賽 | " + " | ".join(n.columns) + " |",
            "|---" * (len(n.columns) + 1) + "|"]
    out += ["| {} | {} |".format(t.upper(), " | ".join("{:,}".format(int(v)) for v in row)) for t, row in n.iterrows()]
    out.append("")

    # ② 抽樣 10 場（ATP，固定種子）
    s = matches[matches["tour"] == "atp"].sample(10, random_state=C.SEED)
    cols = ["season", "tourney_name", "round", "winner_name", "loser_name", "score",
            "w_ace", "w_1stIn", "w_svpt", "w_1stWon", "w_2ndWon", "l_ace", "l_1stIn", "l_svpt", "l_1stWon", "l_2ndWon"]
    samp = s[cols].copy()
    for c in ["official_url", "官網_w_ace", "官網_w_1st_in%", "官網_w_1st_won%", "官網_w_2nd_won%",
              "官網_l_ace", "官網_l_1st_in%", "官網_l_1st_won%", "官網_l_2nd_won%", "是否一致", "備註"]:
        samp[c] = ""
    samp.to_csv(C.OUT_DIR / "verification_sample10.csv", index=False, encoding="utf-8-sig")
    out += ["## ② 抽樣 10 場（待人工核對）", "",
            "以種子 {} 隨機抽出 10 場 ATP 比賽，存於 `outputs/verification_sample10.csv`。".format(C.SEED),
            "**這一步程式無法代勞**：請逐場到 ATP 官網（atptour.com → Scores → 該賽事 → Match Stats）抄錄數字，填入右側空欄。", ""]
    out += ["| # | 年 | 賽事 | 輪次 | 勝方 | 敗方 | 比分 |", "|---|---|---|---|---|---|---|"]
    for i, (_, r) in enumerate(s.iterrows(), 1):
        out.append("| {} | {} | {} | {} | {} | {} | {} |".format(i, r["season"], r["tourney_name"], r["round"],
                                                                r["winner_name"], r["loser_name"], r["score"]))
    out.append("")

    # ③ 極端值
    out += ["## ③ 極端值", ""]
    rng = {k: (min(matches["w_" + k].min(), matches["l_" + k].min()),
               max(matches["w_" + k].max(), matches["l_" + k].max())) for k in METRICS}
    for k, (lo, hi) in rng.items():
        out.append("- {}：最小 {:.3f}，最大 {:.3f}".format(METRICS[k][0], lo, hi))
        if k not in ("aces",):
            assert 0 <= lo and hi <= 1, k
    top = matches.loc[matches[["w_ace", "l_ace"]].max(axis=1).nlargest(3).index]
    out.append("- Ace 最多的 3 場（人工確認是否合理，多為五盤長賽）：")
    for _, r in top.iterrows():
        out.append("  - {} {} {} vs {}，Ace {} / {}，比分 {}".format(r["season"], r["tourney_name"], r["winner_name"],
                                                               r["loser_name"], int(r["w_ace"]), int(r["l_ace"]), r["score"]))
    out.append("")

    # ④ 缺漏
    out += ["## ④ 缺漏", ""]
    for tour in C.TOURS:
        raw = load_raw(tour)
        raw = raw[raw["tourney_level"].isin(C.TOUR_LEVELS[tour])]
        miss = raw.groupby("season")["w_svpt"].apply(lambda x: x.isna().mean())
        out.append("- {} 巡迴賽等級缺技術統計比例（依年）：{}".format(
            tour.upper(), "、".join("{} {:.1%}".format(y, v) for y, v in miss.items())))
    out += ["", "缺漏集中在小型賽事與部分年份，屬「來源未記錄」而非隨機遺失，可能讓小型賽事的樣本略少。", ""]

    if players is not None:
        out += players_check(matches, players)
    out += hand_check(matches)
    (C.OUT_DIR / "verification_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    return out
