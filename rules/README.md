# 共用分流规则

编辑 [src](src) 下的文本，生成并提交 [dist](dist)。客户端只订阅 dist。每个文件对应一个策略，规则行内不写策略。保留常用公司的独立入口，单独切换某家公司时无需拆分通用列表。

| 顺序 | 文件 | Loon | Surge | 范围 |
| --- | --- | --- | --- | --- |
| 1 | reject.list | REJECT | REJECT | 广告域名和限定路径 |
| 2 | meta.list | AI | AI | Muse、Meta 登录、聊天、附件和社交产品 |
| 3 | telegram.list | VPN | VPN | Telegram 域名和 IPv4、IPv6 网段 |
| 4 | openai.list | AI | AI | ChatGPT、Codex、Sora |
| 5 | google-media.list | US | US | YouTube、YouTube Music、谷歌相册 |
| 6 | google.list | AI | AI | Google、Gemini、AGY |
| 7 | x.list | AI | AI | X、Twitter、Grok、xAI |
| 8 | anthropic.list | AI | AI | Claude、Anthropic |
| 9 | us.list | AI | AI | Cursor、Grok Bot 的 Cursor API 和工作区（cursorvm.com）、其他美国出口服务和开发工具 |
| 10 | direct.list | DIRECT | DIRECT | 国内 AI、国内服务、媒体、局域网相关域名与直连补充 |
| 11 | stock.list | VPN | VPN | 证券与券商域名及网段（富途、Moomoo、长桥、老虎、嘉信） |
| 12 | vpn.list | VPN | VPN | 国际 AI、共享登录与支付、普通代理和通用后备 |

订阅示例为 `https://cdn.jsdelivr.net/gh/yeafel/surge-list/rules/dist/meta.list`。推送到 `master` 更新 `rules/dist/*.list` 时，GitHub Actions 会自动刷新 jsDelivr 边缘缓存。原先只订阅 vpn.list 的客户端需补订 rules/dist/telegram.list，放在 vpn.list 之前。Google 媒体走 US，其余 AI 与美国产品走 AI（fallback 首选节点 + 严格验证 US 兜底）。直连例外要排在通用后备之前，因为后备含 .ai、.hk 等顶级域。证券与券商规则已整合进 stock.list，排在 direct.list 与 vpn.list 之间。局域网规则由 Loon 的 LAN 或 Surge 的 SYSTEM 补充。保留各设备的 Tailscale、插件例外、GEOIP 与 FINAL。VPN 只选新加坡节点。

四端共用的普通域名直接维护在对应的 src 列表。保留 DOMAIN 与 DOMAIN-SUFFIX 的匹配范围。Project Indigo 的 S3 主机精确命中 us.list，其他 AWS 请求继续由 vpn.list 处理。Gemini 进程规则、Tailscale、Loon 插件直连例外及设备专用规则留在客户端。

## 维护与验证

在仓库根目录执行以下命令。Python 3.10 以上即可，生成和测试都不联网。

```sh
python3 scripts/build-loon.py
python3 scripts/build-loon.py --check
python3 tests/loon-products.py
git diff -- rules
```

生成器拒绝跨策略遮蔽、未经审核的关键字、重复或不规范网段及无效正则。同策略下前面的父域名已覆盖后续子域时只保留前者。新增服务要同步更新测试里的目标域名和反例。更换列表地址时先核对 CDN 内容并下载，再替换原规则。发布后检查客户端的订阅条数和实际命中。HTTPS 路径规则的效果取决于客户端是否能看到请求路径。

## 来源与更新

- 五份独立公司规则和通用规则由本仓库维护。旧根目录列表及 loon/products 已删除，不参与新配置的生成。
- Google 地区域名取自 [Google 支持的域名](https://www.google.com/supported_domains)，另补常用服务域名。使用完整后缀避免误命中其他域名。
- [Telegram 公布的网段](https://core.telegram.org/resources/cidr.txt) 单独存于 src/telegram.list。更新前人工核对新增和删除的网段，同步核对测试中的独立基准。地址段不能用更大的聚合网段替代。历史 5.28.195.2 美国例外、非官方大段及无明确用途的 182.50.10.67 不再强制分流。
- [Sukka](https://github.com/SukkaW/Surge) 的 [直连](https://ruleset.skk.moe/List/non_ip/direct.conf)、[国内补充](https://ruleset.skk.moe/List/ip/domestic.conf)、[Telegram 域名](https://ruleset.skk.moe/List/non_ip/telegram.conf)、[全球代理](https://ruleset.skk.moe/List/non_ip/global.conf) 和 [AI](https://ruleset.skk.moe/List/non_ip/ai.conf) 使用本地快照或修改版，遵循 [AGPL 3.0](../loon/LICENSE)。2026-12-22 按出口重分配并缩小关键字范围。上游更新不自动进入生产列表，复核差异后再更新 src。
