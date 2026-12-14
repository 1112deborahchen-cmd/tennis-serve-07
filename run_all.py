"""一鍵重跑全部流程：python3 run_all.py

下載（含快取與雜湊驗證）→ 清洗 → 計算指標 → 分析 → 查證 → 輸出網頁資料。
"""
import json
import random

import numpy as np

from src import config as C
from src import download
from src.analyze import analyze
from src.clean import build_all
from src.players import build as build_players
from src.verify import main as verify

random.seed(C.SEED)
np.random.seed(C.SEED)


def key_numbers(result, matches):
    atp = result["tours"]["atp"]["surfaces"]["All"]
    hw = {k: v["higher_wins"]["rate"] for k, v in atp["metrics"].items()}
    return {
        "atp_matches": int((matches["tour"] == "atp").sum()),
        "wta_matches": int((matches["tour"] == "wta").sum()),
        "atp_first_won_higher_wins": hw["first_won"],
        "atp_second_won_higher_wins": hw["second_won"],
        "atp_ace_rate_higher_wins": hw["ace_rate"],
        "atp_first_in_higher_wins": hw["first_in"],
        "atp_rank_baseline": atp["baseline_rank"]["rate"],
    }


def main():
    download.main()
    matches, log = build_all()
    result, _ = analyze(matches)
    result["players"], _ = build_players(matches)
    verify(matches, result["players"])
    result["cleaning_log"] = log.to_dict(orient="records")
    result["source"] = {
        "dataset": "Jeff Sackmann tennis_atp / tennis_wta（CC BY-NC-SA 4.0）",
        "mirror": "https://github.com/{}/tree/{}".format(C.MIRROR_REPO, C.MIRROR_COMMIT),
        "commit": C.MIRROR_COMMIT, "years": [C.YEARS[0], C.YEARS[-1]], "seed": C.SEED,
    }
    result["key_numbers"] = key_numbers(result, matches)
    payload = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    C.WEB_DATA.write_text(payload, encoding="utf-8")
    # data.js：讓 index.html 直接雙擊開啟（file://）也能讀到資料，不需要架伺服器
    (C.WEB_DATA.parent / "data.js").write_text("window.SERVE_DATA=" + payload + ";\n", encoding="utf-8")
    (C.OUT_DIR / "key_numbers.json").write_text(json.dumps(result["key_numbers"], ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    print("\n=== 關鍵數字（應與 README 相符）===")
    for k, v in result["key_numbers"].items():
        print("{:<30} {}".format(k, v))


if __name__ == "__main__":
    main()
