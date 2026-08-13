"""
afdian-watch - 爱发电打赏监控（静默后台运行版）
每 N 秒查询一次订单，发现新打赏立即打印提醒。
设计给 cron / 后台任务使用：无输出=无新订单；有新订单才输出。
"""
import hashlib
import json
import os
import sys
import time
import urllib.request

USER_ID = os.environ.get("AFDIAN_USER_ID", "")
TOKEN = os.environ.get("AFDIAN_TOKEN", "")
INTERVAL = int(os.environ.get("AFDIAN_INTERVAL", "300"))  # 默认300秒查一次
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".seen_orders.json")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def sign(params: str, ts: int) -> str:
    raw = f"{TOKEN}params{params}ts{ts}user_id{USER_ID}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def fetch_orders() -> list:
    params = json.dumps({"page": 1}, ensure_ascii=False, separators=(",", ":"))
    ts = int(time.time())
    body = json.dumps({
        "user_id": USER_ID, "params": params, "ts": ts, "sign": sign(params, ts),
    }).encode("utf-8")
    req = urllib.request.Request("https://afdian.com/api/open/query-order", data=body, headers={
        "Content-Type": "application/json",
        "User-Agent": UA,
        "Accept": "application/json",
        "Origin": "https://afdian.com",
        "Referer": "https://afdian.com/dashboard/dev",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("ec") != 200:
        return []
    return data.get("data", {}).get("list", [])


def load_seen() -> set:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_seen(seen: set):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f)


def main():
    if not USER_ID or not TOKEN:
        print("ERROR: 需要环境变量 AFDIAN_USER_ID 和 AFDIAN_TOKEN")
        return 1
    seen = load_seen()
    while True:
        try:
            orders = fetch_orders()
            for o in orders:
                tn = o.get("out_trade_no", "")
                if not tn or tn in seen:
                    continue
                seen.add(tn)
                save_seen(seen)
                if o.get("status") == 2:
                    amount = o.get("show_amount", "?")
                    title = o.get("title", "?")
                    remark = o.get("remark") or ""
                    print(f"🎉 新打赏！{title} | ¥{amount} | 留言: {remark}")
                    sys.stdout.flush()
        except Exception as e:
            # 静默吞掉临时错误，下次再试
            pass
        time.sleep(INTERVAL)


if __name__ == "__main__":
    sys.exit(main())
