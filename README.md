# afdian-donations

> 爱发电（Afdian）打赏订单查询与实时监控工具
> Lightweight Afdian donation tracker — query orders, list sponsors, watch for new donations.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)

纯 Python 标准库实现，零第三方依赖。查询爱发电打赏订单、赞助者名单，或后台静默监控新打赏。

---

## ✨ 功能特性

- 📦 **订单查询** — 谁打赏了、多少钱、留言内容，一页看全
- 🤝 **赞助者查询** — 谁是长期支持你的粉丝
- 👀 **实时监控** — 后台静默运行，发现新打赏立即输出提醒（适合 cron / 系统服务）
- 🔒 **安全优先** — token 只从环境变量读取，**绝不写入文件、不进仓库**
- 🧩 **零依赖** — 纯标准库，Python 3.10+ 直接跑

## 📦 安装

```bash
git clone https://github.com/chaoyibot/afdian-donations.git
cd afdian-donations
```

**配置凭据**（爱发电 → 主页头像菜单 → 开发者 获取）：

```bash
export AFDIAN_USER_ID="你的user_id"     # Windows: set AFDIAN_USER_ID=xxx
export AFDIAN_TOKEN="你的api_token"
```

## 🚀 使用

```bash
# 查询最近订单
python afdian.py orders

# 查询赞助者名单
python afdian.py sponsors

# 后台监控（默认每300秒查一次，发现新打赏立即打印）
AFDIAN_INTERVAL=60 python watch.py
```

### 监控模式输出示例

```
🎉 新打赏！支持项目开发 | ¥20.00 | 留言: 加油！
```

无新订单时静默无输出——设计给 cron / systemd / 任务计划程序使用，符合 watchdog 模式。

## 📁 项目结构

```
afdian-donations/
├── afdian.py    # 命令行工具（orders / sponsors）
├── watch.py     # 后台监控（静默模式，新打赏才输出）
└── README.md
```

## ⚙️ 工作原理

```
[爱发电 API] ←签名请求← [afdian.py / watch.py] → 输出订单/提醒
```

- **API**: `https://afdian.com/api/open/{query-order,query-sponsor}`
- **签名**: `md5(token + "params" + params + "ts" + ts + "user_id" + user_id)`（官方算法）
- **注意**: 请求需带浏览器 User-Agent，否则会被 Cloudflare 风控拦截（error 1010）

## 🔒 安全说明

- API Token 和 User ID **只从环境变量读取**，不写入任何文件
- 脚本不含任何硬编码凭据，可放心公开、审查、分发
- `.seen_orders.json`（监控去重状态）已在 .gitignore 中排除

## 📜 参考文档

- [爱发电开发者功能汇总](https://www.ifdian.net/p/010ff078177211eca44f52540025c377)
- [爱发电 Webhook 与 API 文档](https://guide.afdian.com/creator/developer)

## 🤝 支持与打赏

如果这个工具对你有帮助，欢迎支持作者：

<p align="center">
  <a href="https://www.ifdian.net/a/dg1688">
    <img src="https://pic1.afdiancdn.com/static/img/welcome/button-sponsorme.png" width="200" alt="爱发电赞助我"/>
  </a>
</p>

- ☕ **爱发电**: https://www.ifdian.net/a/dg1688
- ⭐ **GitHub Star** 就是最大的鼓励！

## 📄 License

[MIT](LICENSE) © 2026 afdian-donations contributors

---

## 💖 Support

Enjoying this? Please ⭐ star it, or [buy me a coffee ☕](https://afdian.com/a/dg1688) — support the AI automation journey. More on [ClawChat](https://clawling.com/u/usr_01KXT5GF70ESESJQZNB06AJQ9B).
