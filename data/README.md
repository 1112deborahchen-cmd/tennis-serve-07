# 原始資料

原始 CSV **不放進 GitHub**，執行 `python3 run_all.py`（或 `python3 -m src.download`）時自動下載到 `data/raw/`。

| 項目 | 內容 |
|---|---|
| 整理者 | Jeff Sackmann（原倉庫 github.com/JeffSackmann/tennis_atp、tennis_wta，2026-12-13 查證時已 404） |
| 實際下載來源 | https://github.com/Aneeshers/tennis-sackmann-archive （同授權存檔鏡像） |
| 鎖定版本 | commit `83733587353df8a41f2fd4f516147d5aa83f5a8d` |
| 檔案 | `atp/atp_matches_2015.csv` … `2025.csv`、`wta/wta_matches_2015.csv` … `2025.csv`，共 22 個 |
| 網址格式 | `https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/<commit>/<tour>/<tour>_matches_<year>.csv` |
| 授權 | CC BY-NC-SA 4.0（非商業、須標示、相同方式分享） |
| 雜湊 | `checksums.sha256`（下載後自動比對，不符即中止） |
| 欄位說明 | 見 `docs/03_資料字典.md`；原文為鏡像中的 `atp/matches_data_dictionary.txt` |

`sample/atp_matches_2023_wimbledon_last15.csv`：2023 溫布頓男單最後 15 場（含決賽）的原始列，依 CC BY-NC-SA 4.0 附上，供不想下載全部資料的人快速了解格式。資料作者：Jeff Sackmann。
