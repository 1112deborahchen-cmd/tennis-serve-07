"""下載原始比賽 CSV。

四件必做事：
- 節流：每次實際下載之間至少間隔 THROTTLE_SECONDS 秒
- 重試：失敗時指數退避重試 MAX_RETRIES 次
- 快取：檔案已存在且雜湊正確就不重新下載
- 紀錄：每次下載寫入 outputs/logs/download.log
並以 data/checksums.sha256 驗證檔案未被竄改／版本一致。
"""
import hashlib
import logging
import sys
import time
import urllib.request

from . import config as C


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_expected():
    if not C.CHECKSUM_FILE.exists():
        return {}
    out = {}
    for line in C.CHECKSUM_FILE.read_text().splitlines():
        if line.strip():
            digest, name = line.split()
            out[name] = digest
    return out


def fetch(url, dest, log):
    for attempt in range(1, C.MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tennis-serve-course-project/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            dest.write_bytes(data)
            log.info("downloaded %s (%d bytes)", url, len(data))
            return
        except Exception as e:  # noqa: BLE001 — 記錄後重試
            wait = 2 ** attempt
            log.warning("attempt %d failed for %s: %s; retry in %ds", attempt, url, e, wait)
            time.sleep(wait)
    raise RuntimeError("下載失敗：" + url)


def main():
    C.RAW_DIR.mkdir(parents=True, exist_ok=True)
    C.LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(C.LOG_DIR / "download.log", encoding="utf-8"),
                  logging.StreamHandler(sys.stdout)],
    )
    log = logging.getLogger("download")
    expected = load_expected()
    actual = {}
    for tour in C.TOURS:
        for year in C.YEARS:
            name = "{}_matches_{}.csv".format(tour, year)
            dest = C.RAW_DIR / name
            if dest.exists() and (name not in expected or sha256(dest) == expected[name]):
                log.info("cache hit %s", name)
            else:
                url = C.RAW_URL.format(repo=C.MIRROR_REPO, sha=C.MIRROR_COMMIT, tour=tour, year=year)
                fetch(url, dest, log)
                time.sleep(C.THROTTLE_SECONDS)
            actual[name] = sha256(dest)
            if name in expected and actual[name] != expected[name]:
                raise SystemExit("雜湊不符：{}（預期 {}，實得 {}）".format(name, expected[name], actual[name]))
    if not expected:
        C.CHECKSUM_FILE.write_text("".join("{}  {}\n".format(d, n) for n, d in sorted(actual.items())))
        log.info("已建立 %s", C.CHECKSUM_FILE)
    log.info("全部 %d 個檔案就緒，雜湊驗證通過", len(actual))


if __name__ == "__main__":
    main()
