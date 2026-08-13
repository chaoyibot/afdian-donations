"""
afdian-donations - 爱发电打赏订单查询/监控脚本

用法:
  set AFDIAN_USER_ID=xxx && set AFDIAN_TOKEN=xxx
  python afdian.py orders      # 查询最近订单
  python afdian.py sponsors    # 查询赞助者
  python afdian.py watch       # 持续监控新订单（每60秒）

安全: token 只从环境变量读取，绝不写入文件/仓库。
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.request

API_BASE = "https://afdian.com/api/open"
USER_ID = os.environ.get("AFDIAN_USER_ID", "")
TOKEN = os.environ.get("AFDIAN_TOKEN", "")


def sign(params: str, ts: int) -> str:
    """爱发电官方签名: md5(token + 'params' + params + 'ts' + ts + 'user_id' + user_id)"""
    raw = f"{TOKEN}params{params}ts{ts}user_id{USER_ID}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def api_call(endpoint: str, params: dict) -> dict:
    if not USER_ID or not TOKEN:
        raise SystemExit("请先设置环境变量 AFDIAN_USER_ID 和 AFDIAN_TOKEN")
    params_str = json.dumps(params, ensure_ascii=False, separators=(",", ":"))
    ts = int(time.time())
    body = json.dumps({
        "user_id": USER_ID,
        "params": params_str,
        "ts": ts,
        "sign": sign(params_str, ts),
    }).encode("utf-8")
    req = urllib.request.Request(f"{API_BASE}/{endpoint}", data=body, headers={
        "Content-Type": "application/json",
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"),
        "Accept": "application/json",
        "Origin": "https://afdian.com",
        "Referer": "https://afdian.com/dashboard/dev",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"API 错误 {e.code}: {e.read().decode('utf-8', 'replace')}") from e
    if data.get("ec") != 200:
        raise SystemExit(f"接口返回错误: ec={data.get('ec')} em={data.get('em')}")
    return data.get("data", {})


def fmt_order(o: dict) -> str:
    return (f"  💰 {o.get('title','?')} | ¥{o.get('show_amount','?')} "
            f"| 状态:{'成功' if o.get('status')==2 else o.get('status')} "
            f"| 留言:{o.get('remark') or '无'} | {o.get('out_trade_no','')}")


def cmd_orders():
    data = api_call("query-order", {"page": 1})
    orders = data.get("list", [])
    print(f"📦 最近订单（共 {data.get('total_count', 0)} 笔）:")
    for o in orders:
        print(fmt_order(o))
    if not orders:
        print("  （暂无订单）")


def cmd_sponsors():
    data = api_call("query-sponsor", {"page": 1})
    sponsors = data.get("list", [])
    print(f"🤝 赞助者（共 {data.get('total_count', 0)} 位）:")
    for s in sponsors:
        user = s.get("user", {})
        print(f"  {user.get('name','?')} | ¥{s.get('pay_amount','?')} | 连续{s.get('pay_count','?')}个月")
    if not sponsors:
        print("  （暂无赞助者）")


def cmd_watch():
    seen = set()
    print("👀 监控中...（每60秒查一次，Ctrl+C 退出）")
    while True:
        try:
            data = api_call("query-order", {"page": 1})
            for o in data.get("list", []):
                tn = o.get("out_trade_no", "")
                if tn and tn not in seen:
                    seen.add(tn)
                    if o.get("status") == 2:
                        print(f"🆕 新打赏! {fmt_order(o)}")
        except SystemExit as e:
            print(f"  ⚠️ {e}")
        time.sleep(60)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1].lower()
    if cmd == "orders":
        cmd_orders()
    elif cmd == "sponsors":
        cmd_sponsors()
    elif cmd == "watch":
        cmd_watch()
    else:
        print(f"未知命令: {cmd}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
