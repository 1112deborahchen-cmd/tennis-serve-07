# 發球值多少分？職業網球的發球數據與勝率（題目 07）

> 給大學網球教練的情報報告：2015–2025 年 ATP／WTA 巡迴賽 51,545 場單打比賽中，哪一項發球數據和贏球關係最強？場地會不會改變答案？

- 🌐 **互動網頁**：https://1112deborahchen-cmd.github.io/tennis-serve-07/
- 📄 規劃書：[docs/PRD.md](docs/PRD.md)｜專案說明：[CLAUDE.md](CLAUDE.md)｜Skill：[.claude/skills/tennis-serve-analysis/SKILL.md](.claude/skills/tennis-serve-analysis/SKILL.md)

## 一分鐘結論

| 指標（ATP，全部場地） | 數據較高者勝率 |
|---|---|
| 一發得分率 | **82.7%** |
| 二發得分率 | 77.8% |
| Ace 率 | 64.2% |
| 一發進球率 | 57.0% |
| *比較基準：世界排名較高者* | *64.6%* |

一發的**品質**（一發得分率）遠比一發的**穩定度**（進球率）重要；Ace 控制一發得分率後幾乎沒有額外關係。草地上 Ace 的關係稍強、紅土上二發的關係稍強。詳細圖表、訓練建議與「本分析不能回答什麼」請看互動網頁。

## 從零重跑（一行指令）

環境需求：Python 3.9 以上、可連網（第一次下載約 13 MB）。

```bash
git clone https://github.com/1112deborahchen-cmd/tennis-serve-07.git
cd tennis-serve-07
python3 -m pip install -r requirements.txt
python3 run_all.py
```

`run_all.py` 會依序：下載 22 個 CSV（節流、重試、快取、SHA-256 驗證）→ 清洗 → 計算指標 → 分析 → 自動查證 → 輸出網頁資料。全程固定隨機種子 42。

公式單元測試（不需網路）：`python3 -m tests.test_metrics`

### 預期輸出的關鍵數字

執行結束時終端機會印出以下數字，應**完全相同**：

```
atp_matches                    27026
wta_matches                    24519
atp_first_won_higher_wins      0.8274
atp_second_won_higher_wins     0.7775
atp_ace_rate_higher_wins       0.6422
atp_first_in_higher_wins       0.5701
atp_rank_baseline              0.646
```

### 產出檔案

| 檔案 | 內容 |
|---|---|
| `outputs/key_numbers.json` | 上面的關鍵數字 |
| `outputs/summary_higher_wins.csv` | 巡迴賽 × 場地 × 指標的較高者勝率、95% CI、勝敗方平均 |
| `outputs/cleaning_log.csv` | 每個清洗步驟刪除幾場、原因 |
| `outputs/verification_report.md` | 四步查證＋公式手算核對 |
| `outputs/verification_sample10.csv` | 抽樣 10 場，供人工比對 ATP 官網 |
| `outputs/players_top50.csv` | 世界排名前 50 名球員（排名前 50 時至少 10 場）的發球數據，依巡迴賽 × 期間 × 場地 |
| `web/data.json`、`web/data.js` | 網頁用的彙總數字 |

### 看網頁

直接雙擊 `web/index.html` 即可（資料由 `web/data.js` 載入，不需要伺服器）；或 `python3 -m http.server 8000 --directory web` 後開 http://localhost:8000。

## 專案結構

```
run_all.py              一鍵重跑
src/                    config / download / metrics / clean / analyze / players / verify
tests/test_metrics.py   公式單元測試
web/index.html          互動網頁（純 HTML/SVG/JS，無外部相依）
data/README.md          原始資料下載方式、授權、雜湊
data/checksums.sha256   22 個原始檔的 SHA-256
data/sample/            小型樣本（CC BY-NC-SA 4.0）
docs/                   PRD、01 提案 … 07 AI 揭露書
.claude/                Skill 與 Hook 設定
```

## 資料與授權

資料由 **Jeff Sackmann** 整理（tennis_atp／tennis_wta），授權 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。原 GitHub 倉庫已無法存取，本專案改用同授權存檔鏡像 [Aneeshers/tennis-sackmann-archive](https://github.com/Aneeshers/tennis-sackmann-archive) 並鎖定 commit `8373358`。本專案的衍生數字與網頁同樣以 CC BY-NC-SA 4.0 授權，僅供非商業教學用途。
