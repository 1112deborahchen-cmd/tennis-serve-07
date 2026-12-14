"""專案設定：所有「可調整」的參數集中在這裡，確保可重現。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---- 資料來源（固定到特定 commit，確保別人下載到的是同一份檔案）----
# 原始倉庫 github.com/JeffSackmann/tennis_atp、tennis_wta 於 2026 年已無法存取，
# 改用同授權（CC BY-NC-SA 4.0）的存檔鏡像，並鎖定 commit SHA。
MIRROR_REPO = "Aneeshers/tennis-sackmann-archive"
MIRROR_COMMIT = "83733587353df8a41f2fd4f516147d5aa83f5a8d"
RAW_URL = "https://raw.githubusercontent.com/{repo}/{sha}/{tour}/{tour}_matches_{year}.csv"

TOURS = ["atp", "wta"]           # atp = 男子（主分析）；wta = 女子（延伸挑戰）
YEARS = list(range(2015, 2026))  # 2015–2025，共 11 個完整球季（2026 尚未打完，排除）

# ---- 擷取四件必做事：節流、重試、快取、紀錄 ----
THROTTLE_SECONDS = 1.0
MAX_RETRIES = 3
RAW_DIR = ROOT / "data" / "raw"          # 快取（.gitignore 排除，不重新散布原始資料）
CHECKSUM_FILE = ROOT / "data" / "checksums.sha256"
LOG_DIR = ROOT / "outputs" / "logs"

# ---- 分析設定 ----
SEED = 42
SURFACES = ["Hard", "Clay", "Grass"]     # Carpet 2015 年後幾乎沒有比賽，排除
# 只用巡迴賽正賽等級：排除 Davis Cup / BJK Cup（D）、資格賽層級與表演賽
TOUR_LEVELS = {
    "atp": ["G", "M", "A", "F"],
    "wta": ["G", "PM", "P", "I", "F", "W", "T1", "T2"],  # 實際使用的代碼由 clean.py 記錄
}
MIN_SERVE_POINTS = 20  # 單方發球分 < 20 的比賽視為資料異常或提前結束

# ---- 球員層級分析（網頁 ⑥：世界排名前 50 名的發球數據）----
# 排名用「比賽當週」的世界排名（Sackmann winner_rank／loser_rank），不是年終排名。
RANK_GROUPS = [(1, 10, "前 10 名"), (11, 50, "11–50 名"), (51, 100, "51–100 名"), (101, 10 ** 6, "100 名以外")]
TOP_N = 50                 # 球員比較表：只收「比賽當下排名前 50」的場次
PLAYER_MIN_MATCHES = 10    # 球員在該期間至少 10 場（排名前 50 時）才列入，避免小樣本
RECENT_YEARS = [2023, 2024, 2025]

OUT_DIR = ROOT / "outputs"
WEB_DATA = ROOT / "web" / "data.json"
