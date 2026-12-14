# CLAUDE.md — 題目 07「發球值多少分？職業網球的發球數據與勝率」

這份檔案告訴 Claude Code（以及任何接手的人）這個專案是什麼、怎麼跑、有哪些不能違反的規則。
每次開新對話，Claude 會先讀這份檔案。

## 1. 專案一句話

用 2015–2025 年 ATP／WTA 巡迴賽逐場技術統計，回答一位**大學網球教練**的問題：
「一發進球率、一發得分率、二發得分率、Ace 數，哪一項和勝負關係最強？場地（硬地／紅土／草地）會不會改變這個關係？」
最終產出是一個**可互動的情報網頁**（`web/index.html`，部署在 GitHub Pages）與可重跑的分析程式。

- 課程：運動情報蒐集與大數據分析實務研究（碩士班）個人專題，基礎題 07
- 規劃書：`docs/PRD.md`（需求、驗收標準、時程都以它為準）
- 可重用流程：`.claude/skills/tennis-serve-analysis/SKILL.md`

## 2. 課程三條紀律（任何修改都不能違反）

1. **查證**：AI 給的每個數字、每條公式都要能追到來源或手算過。新增指標時，必須在 `src/verify.py` 的手算核對中加入它。
2. **可重現**：`python3 run_all.py` 一行指令要能從零重跑全部流程，且關鍵數字與 README 相同。不准手動改 `outputs/` 或 `web/data.json`。
3. **誠實**：報告與網頁必須保留「本分析不能回答什麼」（至少 3 點）；不誇大成因果；發現自己的瑕疵要寫進 `docs/06_AI使用紀錄.md`。

## 3. 常用指令

```bash
python3 run_all.py              # 一鍵：下載 → 清洗 → 指標 → 分析 → 查證 → 輸出網頁資料
python3 -m tests.test_metrics   # 公式單元測試（不需要網路與原始資料）
python3 -m http.server 8000 --directory web   # 本機預覽網頁（或直接雙擊 web/index.html）
# 部署：把 web/ 推到 gh-pages 分支（GitHub Pages 來源＝gh-pages /）
git subtree split --prefix web -b gh-pages-tmp && git push -f origin gh-pages-tmp:gh-pages && git branch -D gh-pages-tmp
```

環境：Python 3.9 以上，只依賴 `pandas`、`numpy`（見 `requirements.txt`）。**不要引入新套件**，除非 PRD 允許並同步更新 requirements.txt。程式碼要相容 Python 3.9（不用 `match`、不用 `X | Y` 型別寫法）。

## 4. 專案結構

```
run_all.py            一鍵重跑入口
src/config.py         所有參數（年份、資料來源 commit、種子、篩選條件）— 要改設定只改這裡
src/download.py       下載＋四件必做事（節流、重試、快取、紀錄）＋ SHA-256 驗證
src/metrics.py        指標公式的「唯一真實來源」— 公式只能寫在這裡
src/clean.py          篩選規則，每一步都寫進 outputs/cleaning_log.csv
src/analyze.py        較高者勝率、Wilson CI、劑量反應曲線、邏輯迴歸、場地檢定
src/players.py        球員層級：依比賽當週世界排名分組、排名前 50 名球員比較表（網頁 ⑥）
src/verify.py         四步查證＋公式手算核對（assert，不通過就中止）
tests/test_metrics.py 公式單元測試
web/index.html        互動網頁（純 HTML/SVG/JS，無外部相依）；資料讀 web/data.js
docs/                 PRD 與課程要求的 01–07 文件
data/checksums.sha256 原始檔雜湊（提交進版控）；data/raw/ 不提交
```

## 5. 資料來源（重要）

- 原始：Jeff Sackmann `tennis_atp`／`tennis_wta`，授權 **CC BY-NC-SA 4.0**（非商業、須標示、相同方式分享）。
- **原倉庫 github.com/JeffSackmann/tennis_atp 已在 2026 年無法存取（404）**，改用同授權存檔鏡像
  `Aneeshers/tennis-sackmann-archive`，並鎖定 commit `83733587353df8a41f2fd4f516147d5aa83f5a8d`。
- 若要換來源或更新 commit：改 `src/config.py`、刪掉 `data/checksums.sha256` 重新產生，並在 `docs/02_合規檢核.md` 記錄原因。
- 原始 CSV 只放在 `data/raw/`（已 .gitignore），**不重新散布**；網頁只放彙總數字。

## 6. 指標定義（與 ATP 官網一致）

| 代碼 | 名稱 | 公式 |
|---|---|---|
| first_in | 一發進球率 | 1stIn ÷ svpt |
| first_won | 一發得分率 | 1stWon ÷ 1stIn |
| second_won | 二發得分率 | 2ndWon ÷ (svpt − 1stIn)（雙誤算二發失分） |
| aces | Ace 數 | ace |
| ace_rate | Ace 率 | ace ÷ svpt |
| df_rate | 雙誤率 | df ÷ svpt |
| serve_won | 發球總得分率 | (1stWon + 2ndWon) ÷ svpt |

主要分析量「數據較高者勝率」= 同一場中該指標較高的一方贏球的比例（平手不計），比較基準是「世界排名較高者勝率」。

## 7. 已知資料問題（已在 clean.py 處理，不要移除這些規則）

- WTA `surface` 有小寫 `clay` → 統一首字大寫。
- WTA 層級代碼與 ATP 不同（PM/P/I/W），且 2025 年混入 ITF `35+H`／`50+H` → 只保留巡迴賽等級。
- 部分 WTA 比賽次數被**重複累加約 8 倍**（例：2021 Strasbourg 兩盤 640 個發球分、72 個 Ace），比率看起來正常、單看比率抓不到 → 以「每局平均發球分 4–12」規則排除。
- 2021 Adelaide 與 2022 Adelaide 2 兩場不同比賽發球分完全相同（205／219）→ 疑似複製錯誤，同一規則排除。
- WTA `SvGms` 常以 0 代表缺值 → 不能拿來當分母，改由比分計算局數（搶十 `[10-8]` 不算局）。
- Laver Cup 屬不計積分的表演性團體賽 → 排除。
- Ace 最多的 Karlovic 75、Opelka 67、Isner 64 是真實長盤比賽 → 保留。

## 8. 撰寫與作圖規範

- 文件與網頁用**繁體中文**、台灣用語；數字附單位、樣本數與期間。
- 不准使用圓餅圖、雙 Y 軸、截斷的長條圖（課程扣分項）。比率比較用點圖＋信賴區間。
- 場地配色固定：硬地＝藍、紅土＝橘、草地＝綠松；顏色跟著場地走，篩選時不得重新上色。
- 網頁每張圖都要有：標題、單位、樣本數、期間、可鍵盤操作的 tooltip、資料表檢視。
- 技術統計是「賽後」資料：任何文字都不得寫成「提高 X 就會贏」這類因果或預測語句。

## 9. 與 AI 協作的規則

- 每次有意義的 AI 互動，在 `docs/06_AI使用紀錄.md` 加一列（日期／工具／目的／提示重點／產出／查證方式／結果／AI 是否出錯）。
- `docs/07_AI揭露書.md` **必須由本人撰寫**，Claude 只能提供格式，不得代寫內容。
- 不准把 API 金鑰、密碼、個人資料寫進程式、文件或對話匯出檔。
- 修改 `src/metrics.py` 後必須跑 `python3 -m tests.test_metrics`（專案 hook 會自動執行）。
