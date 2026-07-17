# 01_数据采集 · 使用说明（solo 版）

本目录负责把"公开数据"拉进工作区，供 `02_数据分析` 使用。
solo 优先打透 **一个高价值闭环**：电商评论痛点洞察 → 飞书智能体问答。

## 环境
```bash
# 用 managed Python 建 venv（推荐，隔离依赖）
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 两种数据源
### A. 评论 CSV（最稳，先用这个跑通）
把评论整理成 `sample_reviews.csv` 同款字段（至少要有 `body`），然后：
```bash
python reviews_collector.py --from-csv sample_reviews.csv
```
输出：`../02_数据分析/raw/reviews.json`

### B. Google Trends（无 key，看需求季节/区域/竞品声量）
```bash
python google_trends_collector.py
```
输出：`../02_数据分析/raw/google_trends.json`
> 需联网；被限流会自动退避重试。

### C. Amazon 实时抓取（扩展预留，暂不直连）
```bash
python reviews_collector.py --asin B0XXXXXX --market com
```
⚠️ Amazon 反爬严格，脚本默认不直连爬取，仅留骨架。
生产建议走官方 PA-API 或合规数据商，避免账号/IP 风险。

## solo 节奏建议
1. 现在用 `sample_reviews.csv` 把整条链路跑通（采集→分析→智能体）。
2. 等报名后（8/3 起）再补真实数据：自己导出/整理 30~100 条真实评论替换样例。
3. Google Trends 作为"加分项"补充区域市场判断，不必一开始做。

## 字段约定（归一化后）
`product, title, body, rating, date, source, url`
