# 自動查證報告

資料：Aneeshers/tennis-sackmann-archive @ `8373358`，2015–2025 年

## ① 數量檢查

- ATP：大滿貫單打每年應有 127 場 × 4 = 508 場（2020 年溫布頓停辦為 381 場）→ 全部相符 ✅
- WTA：大滿貫單打每年應有 127 場 × 4 = 508 場（2020 年溫布頓停辦為 381 場）→ 全部相符 ✅

清洗後場數（依場地）：

| 巡迴賽 | Clay | Grass | Hard |
|---|---|---|---|
| ATP | 8,179 | 3,077 | 15,770 |
| WTA | 6,453 | 2,926 | 15,140 |

## ② 抽樣 10 場（待人工核對）

以種子 42 隨機抽出 10 場 ATP 比賽，存於 `outputs/verification_sample10.csv`。
**這一步程式無法代勞**：請逐場到 ATP 官網（atptour.com → Scores → 該賽事 → Match Stats）抄錄數字，填入右側空欄。

| # | 年 | 賽事 | 輪次 | 勝方 | 敗方 | 比分 |
|---|---|---|---|---|---|---|
| 1 | 2024 | Roland Garros | R32 | Corentin Moutet | Sebastian Ofner | 3-6 6-4 6-4 6-1 |
| 2 | 2020 | Adelaide | R16 | Alex Bolt | Jan Lennard Struff | 6-3 6-4 |
| 3 | 2023 | Stuttgart | R16 | Jan Lennard Struff | Tommy Paul | 7-6(4) 7-6(5) |
| 4 | 2017 | Budapest | R32 | Robin Haase | Diego Schwartzman | 6-1 6-3 |
| 5 | 2021 | Newport | QF | Kevin Anderson | Jack Sock | 6-7(5) 6-2 6-4 |
| 6 | 2016 | Rotterdam | QF | Gael Monfils | Alexander Zverev | 7-6(4) 6-3 |
| 7 | 2021 | Australian Open | R64 | Radu Albot | Christopher Oconnell | 6-2 7-5 7-6(8) |
| 8 | 2019 | Queen's Club | R16 | Stefanos Tsitsipas | Jeremy Chardy | 4-6 7-6(0) 7-6(4) |
| 9 | 2019 | Australian Open | R64 | Pierre Hugues Herbert | Hyeon Chung | 6-2 1-6 6-2 6-4 |
| 10 | 2019 | Sofia | QF | Daniil Medvedev | Martin Klizan | 6-4 6-1 |

## ③ 極端值

- 一發進球率：最小 0.256，最大 0.982
- 一發得分率：最小 0.091，最大 1.000
- 二發得分率：最小 0.000，最大 1.000
- Ace 數（每場）：最小 0.000，最大 75.000
- Ace 率：最小 0.000，最大 0.476
- 雙誤率：最小 0.000，最大 0.360
- 發球總得分率：最小 0.176，最大 0.970
- Ace 最多的 3 場（人工確認是否合理，多為五盤長賽）：
  - 2017 Australian Open Ivo Karlovic vs Horacio Zeballos，Ace 75 / 33，比分 6-7(6) 3-6 7-5 6-2 22-20
  - 2019 Australian Open Thomas Fabbiano vs Reilly Opelka，Ace 2 / 67，比分 6-7(15) 6-2 6-4 3-6 7-6(5)
  - 2018 Wimbledon John Isner vs Ruben Bemelmans，Ace 64 / 7，比分 6-1 6-4 6-7(6) 6-7(3) 7-5

## ④ 缺漏

- ATP 巡迴賽等級缺技術統計比例（依年）：2015 0.4%、2016 0.7%、2017 1.1%、2018 0.9%、2019 1.2%、2020 0.4%、2021 3.5%、2022 0.9%、2023 0.7%、2024 0.7%、2025 0.3%
- WTA 巡迴賽等級缺技術統計比例（依年）：2015 22.8%、2016 0.2%、2017 0.2%、2018 0.4%、2019 0.5%、2020 0.2%、2021 1.2%、2022 1.9%、2023 1.0%、2024 0.8%、2025 1.2%

缺漏集中在小型賽事與部分年份，屬「來源未記錄」而非隨機遺失，可能讓小型賽事的樣本略少。

## ⑤ 球員層級（網頁 ⑥）查證

- ATP：四個排名組場次 53,976 ＋ 無排名 76 ＝ 54,052 ＝ 2 × 比賽數 ✅
- WTA：四個排名組場次 48,927 ＋ 無排名 111 ＝ 49,038 ＝ 2 × 比賽數 ✅

Novak Djokovic 2023 年（排名前 50 時的 59 場，53 勝）：原始次數加總後以分數重算，與網頁資料比對（四捨五入到 4 位）。

| 指標 | 加總後代入 | 手算 | 網頁資料 | 一致 |
|---|---|---|---|---|
| 一發進球率 | 3252 ÷ 5082 | 0.6399 | 0.6399 | ✅ |
| 一發得分率 | 2499 ÷ 3252 | 0.7685 | 0.7685 | ✅ |
| 二發得分率 | 1047 ÷ (5082 − 3252) | 0.5721 | 0.5721 | ✅ |
| Ace 數（每場） | 429 ÷ 59 場 | 7.2712 | 7.2712 | ✅ |
| Ace 率 | 429 ÷ 5082 | 0.0844 | 0.0844 | ✅ |
| 雙誤率 | 174 ÷ 5082 | 0.0342 | 0.0342 | ✅ |
| 發球總得分率 | (2499 + 1047) ÷ 5082 | 0.6978 | 0.6978 | ✅ |

### 公式手算核對：2023 Wimbledon Carlos Alcaraz vs Novak Djokovic

以分數（Fraction）獨立重算，與 metrics.py 的結果比對，誤差須 < 1e-12。

| 球員 | 指標 | 公式（代入原始次數） | 手算 | 程式 | 一致 |
|---|---|---|---|---|---|
| Carlos Alcaraz | 一發進球率 | 94 ÷ 150 | 0.6267 | 0.6267 | ✅ |
| Carlos Alcaraz | 一發得分率 | 66 ÷ 94 | 0.7021 | 0.7021 | ✅ |
| Carlos Alcaraz | 二發得分率 | 28 ÷ (150 − 94) | 0.5000 | 0.5000 | ✅ |
| Carlos Alcaraz | Ace 數（每場） | 9 | 9.0000 | 9.0000 | ✅ |
| Carlos Alcaraz | Ace 率 | 9 ÷ 150 | 0.0600 | 0.0600 | ✅ |
| Carlos Alcaraz | 雙誤率 | 7 ÷ 150 | 0.0467 | 0.0467 | ✅ |
| Carlos Alcaraz | 發球總得分率 | (66 + 28) ÷ 150 | 0.6267 | 0.6267 | ✅ |
| Novak Djokovic | 一發進球率 | 118 ÷ 184 | 0.6413 | 0.6413 | ✅ |
| Novak Djokovic | 一發得分率 | 73 ÷ 118 | 0.6186 | 0.6186 | ✅ |
| Novak Djokovic | 二發得分率 | 37 ÷ (184 − 118) | 0.5606 | 0.5606 | ✅ |
| Novak Djokovic | Ace 數（每場） | 2 | 2.0000 | 2.0000 | ✅ |
| Novak Djokovic | Ace 率 | 2 ÷ 184 | 0.0109 | 0.0109 | ✅ |
| Novak Djokovic | 雙誤率 | 3 ÷ 184 | 0.0163 | 0.0163 | ✅ |
| Novak Djokovic | 發球總得分率 | (73 + 37) ÷ 184 | 0.5978 | 0.5978 | ✅ |
