"""
Google Trends 采集脚本（无需 API key）
用法：
    python google_trends_collector.py
输出：
    ../02_数据分析/raw/google_trends.json

说明：
    - 用 pytrends 拉取泳池机器人赛道核心关键词的搜索趋势，
      用于判断需求季节性、区域热度、竞品声量对比。
    - 纯公开数据，无合规风险，solo 也能跑。
    - 首次运行需联网；若被限流，脚本会自动退避重试。
"""
from __future__ import annotations
import json
import os
import time
from datetime import datetime

from pytrends.request import TrendReq

# 赛道核心关键词：星迈创新(Beatbot) + 主要竞品
KEYWORDS = [
    "pool cleaning robot",
    "Beatbot pool robot",
    "Dolphin pool robot",
    "Aiper pool robot",
    "Maytronics pool robot",
    "cordless pool robot",
]

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "02_数据分析", "raw")
OUT_FILE = os.path.join(OUT_DIR, "google_trends.json")


def fetch_interest_over_time(pytrends: TrendReq, keywords: list[str]) -> dict:
    """拉取关键词随时间的热度（最近 5 年，按月）。"""
    pytrends.build_payload(keywords, timeframe="2019-01-01 2026-06-30", geo="")
    return pytrends.interest_over_time()


def fetch_interest_by_region(pytrends: TrendReq, keyword: str) -> dict:
    """拉取单关键词按国家/地区的热度，用于区域市场判断。"""
    pytrends.build_payload([keyword], timeframe="2025-01-01 2026-06-30", geo="")
    return pytrends.interest_by_region(resolution="COUNTRY", inc_low_vol=True)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    pytrends = TrendReq(hl="en-US", tz=480, retries=3, backoff_factor=0.5)

    result: dict = {"keywords": KEYWORDS, "generated_at": datetime.now().isoformat()}

    # 1) 随时间趋势
    try:
        df = fetch_interest_over_time(pytrends, KEYWORDS)
        result["interest_over_time"] = json.loads(df.reset_index().to_json(orient="records"))
        print(f"[OK] 随时间趋势：{len(result['interest_over_time'])} 条记录")
    except Exception as e:  # noqa: BLE001
        print(f"[WARN] 随时间趋势失败：{e}")
        result["interest_over_time"] = []

    # 2) 分区域热度（逐词，避免 payload 过大）
    region_data: dict[str, list] = {}
    for kw in ["pool cleaning robot", "Beatbot pool robot", "Aiper pool robot"]:
        try:
            df = fetch_interest_by_region(pytrends, kw)
            region_data[kw] = json.loads(df.reset_index().to_json(orient="records"))
            print(f"[OK] 区域热度：{kw} -> {len(region_data[kw])} 个国家/地区")
            time.sleep(1.5)  # 礼貌性退避
        except Exception as e:  # noqa: BLE001
            print(f"[WARN] 区域热度失败({kw})：{e}")
            region_data[kw] = []
    result["interest_by_region"] = region_data

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"[DONE] 已写入 {os.path.abspath(OUT_FILE)}")


if __name__ == "__main__":
    main()
