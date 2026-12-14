---
name: tennis-serve-analysis
description: 用 Jeff Sackmann 的 ATP/WTA 逐場技術統計，分析發球數據（一發進球率、一發得分率、二發得分率、Ace）與勝負的關係，並更新互動網頁。當使用者要重跑分析、新增指標或年份、換資料來源、查證某場比賽的數字、或更新 web/ 網頁時使用。
---

# 網球發球數據分析 Skill

這個 Skill 把題目 07 的完整流程固定下來，讓 Claude（或任何人）每次都用同樣的步驟、同樣的查證標準完成工作。
專案規則見根目錄 `CLAUDE.md`，需求與驗收標準見 `docs/PRD.md`。

## 什麼時候用

- 「重跑分析」「更新到最新年份」「加一個新指標（例如破發點挽救率）」
- 「資料來源掛了／換 commit」
- 「幫我核對某一場比賽」「手算某個比率」
- 「網頁要加一張圖／改文字」

## 步驟

### 步驟 1：確認資料來源仍可取得（每次都做，這是第一個查證）

```bash
gh api repos/Aneeshers/tennis-sackmann-archive/commits/main --jq .sha
```

- 與 `src/config.py` 的 `MIRROR_COMMIT` 比較。**不要自動改成最新 commit**：換 commit 會改變結果，要先問使用者。
- 若鏡像也失效：可用 Hugging Face 上同名資料集；換來源時要在 `docs/02_合規檢核.md` 寫明原因與日期，並刪除 `data/checksums.sha256` 讓下載程式重建。
- 確認授權仍為 CC BY-NC-SA 4.0。

### 步驟 2：一鍵重跑

```bash
python3 -m tests.test_metrics   # 先跑公式測試（不需網路）
python3 run_all.py              # 下載（快取）→ 清洗 → 分析 → 查證 → 輸出 web/data.js
```

跑完把最後印出的「關鍵數字」和 `README.md`、`docs/PRD.md` §8 比對。**數字變了就要找出原因**（換年份？改了篩選？），不能直接改 README 了事。

### 步驟 3：讀查證報告

打開 `outputs/verification_report.md`，逐項確認：
1. **數量**：大滿貫每年 508 場（2020 年 381 場）是否相符。
2. **極端值**：Ace 最多的比賽是否為真實長盤（Karlovic 75、Opelka 67、Isner 64 是真的）。出現新的怪值要追到原始列，判斷是資料錯誤還是真實事件。
3. **缺漏**：哪幾年、哪個巡迴賽缺技術統計（WTA 2015 約 23%）。
4. **公式手算**：表格全部 ✅。
5. **球員層級（網頁 ⑥）**：四個排名組場次＋無排名場次＝2 × 比賽數；Djokovic 2023 的加總比率以分數手算全部 ✅。球員層級的結論（例如哪項指標與勝率最相關）要由資料計算，不能沿用逐場分析的結論。
6. **抽樣 10 場**：`outputs/verification_sample10.csv` 需由**人**到 ATP 官網比對；Claude 可以用瀏覽器 MCP 協助開頁面，但要把網址與截圖留在 `docs/04_查證紀錄.md`。

### 步驟 4：（若要）新增指標

1. 只在 `src/metrics.py` 的 `METRICS` 與 `compute()` 加公式——**公式只能寫在這一個地方**。
2. 在 `tests/test_metrics.py` 的 `expected()` 用 `Fraction` 獨立寫一次，跑測試。
3. `src/analyze.py` 的 `BINS` 加上劑量反應曲線的分組寬度。
4. 網頁 `web/index.html` 的 `ORDER` 陣列加入代碼。
5. 更新 `CLAUDE.md` §6、`docs/03_資料字典.md`、`docs/PRD.md` §5 的指標表。

### 步驟 5：更新網頁

- 網頁只讀 `web/data.js`（由 `run_all.py` 產生），**不要手改數字**。
- 文字中的關鍵數字盡量由 JS 從資料計算，避免數字與資料不一致。
- 作圖規範：點圖＋95% CI 比較比率；不用圓餅圖、雙 Y 軸、截斷長條圖；場地顏色固定（硬地藍、紅土橘、草地綠松）；每張圖要有資料表與鍵盤可操作的 tooltip。
- 本機預覽：`python3 -m http.server 8000 --directory web`，檢查桌面、手機寬度、深色模式。
- 部署：網頁由 `gh-pages` 分支提供（只含 `web/` 的內容）。更新步驟：
  ```bash
  git push origin main
  git subtree split --prefix web -b gh-pages-tmp && git push -f origin gh-pages-tmp:gh-pages && git branch -D gh-pages-tmp
  ```

### 步驟 6：紀錄

在 `docs/06_AI使用紀錄.md` 加一列：日期、工具／模型、目的、提示重點、產出、怎麼查證、結果（採用／修改／捨棄）、AI 有沒有出錯。

## 公式速查

| 指標 | 公式 |
|---|---|
| 一發進球率 | 1stIn ÷ svpt |
| 一發得分率 | 1stWon ÷ 1stIn |
| 二發得分率 | 2ndWon ÷ (svpt − 1stIn)（雙誤算二發失分） |
| Ace 率 | ace ÷ svpt |
| 雙誤率 | df ÷ svpt |
| 發球總得分率 | (1stWon + 2ndWon) ÷ svpt |

**數據較高者勝率** ＝ 該指標較高一方贏球的場數 ÷（總場數 − 平手場數），95% CI 用 Wilson 法。比較基準：排名較高者勝率。

## 常見陷阱（都實際發生過）

| 陷阱 | 症狀 | 處理 |
|---|---|---|
| 原始倉庫下架 | 下載 404 | 用鎖定 commit 的鏡像（步驟 1） |
| 次數被重複累加 | 兩盤比賽 640 個發球分，但比率正常 | 「每局平均發球分 4–12」規則；只看比率抓不到 |
| `SvGms` 以 0 代表缺值 | 除以 0、每局發球分無限大 | 用比分計算局數（搶十不算局） |
| 場地大小寫 | WTA 出現 `clay` | `.str.title()` |
| Ace 數受比賽長度影響 | 五盤長賽 Ace 特別多 | 比較時改用 Ace 率 |
| 把關聯說成因果 | 「一發得分率提高 5% 就多贏…」 | 只說「關係」；技術統計是賽後資料 |
| macOS numpy 假警告 | 邏輯迴歸丟 overflow 警告 | `np.errstate` ＋ `isfinite` 檢查（已處理） |

## 完成的定義

- [ ] `python3 -m tests.test_metrics` 通過
- [ ] `python3 run_all.py` 無錯誤，關鍵數字與 README 一致（或已說明為何改變）
- [ ] `outputs/verification_report.md` 全部 ✅，新極端值已追查
- [ ] 網頁在桌面與手機寬度都正常，無 console 錯誤
- [ ] 「本分析不能回答什麼」仍至少 3 點
- [ ] `docs/06_AI使用紀錄.md` 已更新
