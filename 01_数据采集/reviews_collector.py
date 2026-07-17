"""
电商评论采集脚本（Amazon / 独立站）
用法：
    # 方式 A：直接加载你已有的评论 CSV（最稳，solo 推荐）
    python reviews_collector.py --from-csv my_reviews.csv

    # 方式 B：用 Amazon 商品页 ASIN 尝试抓取（易触发反爬，需自备代理/IP）
    python reviews_collector.py --asin B0XXXXXX --market com

输出：
    ../02_数据分析/raw/reviews.json

CSV 字段（至少包含 body，其余可选）：
    product, title, body, rating, date, source, url

说明：
    - 真实比赛用公开数据即可，不要求实时爬虫。先用方式 A 把样例/导出
      评论喂进去，跑通"痛点聚类 -> 智能体"闭环，是 solo 最高性价比路径。
    - 方式 B 仅为扩展预留；Amazon 反爬严格，生产环境建议走官方 PA-API
      或合规数据商，避免账号/IP 风险。
"""
from __future__ import annotations
import argparse
import csv
import json
import os
import random
import time

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "02_数据分析", "raw")
OUT_FILE = os.path.join(OUT_DIR, "reviews.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def load_from_csv(path: str) -> list[dict]:
    """读取评论 CSV 并归一化为统一结构。"""
    rows: list[dict] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            body = (r.get("body") or r.get("review") or "").strip()
            if not body:
                continue
            rows.append({
                "product": (r.get("product") or "").strip(),
                "title": (r.get("title") or "").strip(),
                "body": body,
                "rating": float(r["rating"]) if (r.get("rating") or "").strip() else None,
                "date": (r.get("date") or "").strip(),
                "source": (r.get("source") or "csv").strip(),
                "url": (r.get("url") or "").strip(),
            })
    return rows


def scrape_amazon(asin: str, market: str) -> list[dict]:
    """
    Amazon 评论抓取占位实现（扩展用）。
    注意：直接 requests 抓评论极易被风控。生产建议：
      1) Amazon Product Advertising API (PA-API 5.0) 拿评论摘要；
      2) 或合规数据商；3) 或本地导出 CSV 走方式 A。
    这里只搭骨架，默认返回空，避免误触发反爬。
    """
    print(f"[INFO] Amazon 抓取骨架已就位（asin={asin}, market={market}）。")
    print("[INFO] 生产环境请接入 PA-API 或合规数据源，本脚本不直连爬取。")
    # TODO: 接入 PA-API 后在此解析并归一化为与 load_from_csv 相同的结构
    return []


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    parser = argparse.ArgumentParser(description="泳池机器人电商评论采集")
    parser.add_argument("--from-csv", help="评论 CSV 路径")
    parser.add_argument("--asin", help="Amazon ASIN（方式 B）")
    parser.add_argument("--market", default="com", help="Amazon 站点后缀，如 com/de/co.uk")
    args = parser.parse_args()

    reviews: list[dict] = []
    if args.from_csv:
        reviews = load_from_csv(args.from_csv)
        print(f"[OK] 从 CSV 载入 {len(reviews)} 条评论")
    elif args.asin:
        reviews = scrape_amazon(args.asin, args.market)
    else:
        print("[WARN] 未指定数据源。用法见文件顶部 docstring。")
        return

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)
    print(f"[DONE] 已写入 {os.path.abspath(OUT_FILE)}（{len(reviews)} 条）")


if __name__ == "__main__":
    main()
