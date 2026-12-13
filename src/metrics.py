"""發球比率指標：每個公式都寫在這裡，且只寫在這裡（單一真實來源）。

輸入是同一位球員在同一場比賽的原始次數（Sackmann 欄位 ace, df, svpt, 1stIn, 1stWon, 2ndWon）。
公式與 ATP 官網「Serve Stats」頁面的定義一致：二發分數 = 發球分 − 一發進球數（雙誤算作二發失分）。
"""

# 指標代碼 → (中文名, 公式說明, 是否為「核心四項」)
METRICS = {
    "first_in":   ("一發進球率",   "1stIn ÷ svpt", True),
    "first_won":  ("一發得分率",   "1stWon ÷ 1stIn", True),
    "second_won": ("二發得分率",   "2ndWon ÷ (svpt − 1stIn)", True),
    "aces":       ("Ace 數（每場）", "ace（原始次數）", True),
    "ace_rate":   ("Ace 率",       "ace ÷ svpt", False),
    "df_rate":    ("雙誤率",       "df ÷ svpt", False),
    "serve_won":  ("發球總得分率", "(1stWon + 2ndWon) ÷ svpt", False),
}
CORE = [k for k, v in METRICS.items() if v[2]]


def compute(ace, df, svpt, first_in, first_won, second_won):
    """回傳 dict：指標代碼 → 數值。輸入可以是純數字或 pandas Series。"""
    second_pts = svpt - first_in
    return {
        "first_in": first_in / svpt,
        "first_won": first_won / first_in,
        "second_won": second_won / second_pts,
        "aces": ace * 1.0,
        "ace_rate": ace / svpt,
        "df_rate": df / svpt,
        "serve_won": (first_won + second_won) / svpt,
    }
