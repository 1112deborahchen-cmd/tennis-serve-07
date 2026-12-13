"""公式單元測試：用 2023 溫布頓男單決賽的原始次數，以分數（Fraction）獨立手算比對。

執行：python3 -m tests.test_metrics（不需要網路與原始資料）
"""
from fractions import Fraction

from src.clean import count_games
from src.metrics import METRICS, compute

# (ace, df, svpt, 1stIn, 1stWon, 2ndWon) — Alcaraz、Djokovic
CASES = {
    "Alcaraz": (9, 7, 150, 94, 66, 28),
    "Djokovic": (2, 3, 184, 118, 73, 37),
}


def expected(ace, df, sv, fi, fw, sw):
    return {
        "first_in": Fraction(fi, sv), "first_won": Fraction(fw, fi), "second_won": Fraction(sw, sv - fi),
        "aces": Fraction(ace), "ace_rate": Fraction(ace, sv), "df_rate": Fraction(df, sv),
        "serve_won": Fraction(fw + sw, sv),
    }


def test_formulas():
    for name, args in CASES.items():
        got, exp = compute(*args), expected(*args)
        assert set(got) == set(METRICS), "metrics.py 與 METRICS 定義不一致"
        for k in METRICS:
            assert abs(got[k] - float(exp[k])) < 1e-12, (name, k, got[k], float(exp[k]))


def test_count_games():
    assert count_games("1-6 7-6(6) 6-1 3-6 6-4") == 46
    assert count_games("3-6 6-4 [10-5]") == 19      # 搶十不算局
    assert count_games("6-7(15) 6-2") == 21


if __name__ == "__main__":
    test_formulas()
    test_count_games()
    print("OK：公式與局數計算測試全部通過")
