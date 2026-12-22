# surge-list

## Loon 与 Surge 共用规则

当前入口为 [loon/products](loon/products)。旧列表继续兼容其他订阅，不要在同一个配置里叠加旧的 Meta 或 AI 列表。策略由客户端指定。

| 文件（按先后顺序） | Loon | Surge |
| --- | --- | --- |
| reject | REJECT | REJECT |
| meta | HK | HK |
| openai | VPN（仅新加坡） | OpenAI-SG（不使用香港兜底） |
| google、x、anthropic、us | US | US |
| priority-proxy | VPN | VPN |
| direct | DIRECT | DIRECT |
| Sukka domestic、direct、telegram | DIRECT、DIRECT、VPN | DIRECT、DIRECT、VPN |
| ai | US | US |
| global、proxy、telegram、Stock | VPN | VPN |

Meta 包括 Muse、账号、聊天、附件及 Meta 旗下服务。X 与 Grok 共用 US。GitHub API 和主站共用 VPN。Google 备用节点组不接管流量。保留两端的 Tailscale、插件例外、局域网与最终规则。Loon 使用 LAN 补充列表，Surge 保持 SYSTEM 规则。

直接维护 products 下的 meta、openai、google、x、anthropic 五个文件。其余带 Generated 注释的文件由根目录自有列表和 Sukka 生成。运行 `python3 scripts/build-loon.py` 后再运行 `python3 tests/loon-products.py`，核对差异后发布。AI 和 global 是 Sukka 的修改版快照，来源见各文件头，许可证见 [AGPL 3.0](loon/LICENSE)。重新生成时需要联网。客户端地址格式为 `https://cdn.jsdelivr.net/gh/yeafel/surge-list@master/loon/products/meta.list`。发布后核对 CDN 和客户端实际加载的条数。


## Google 独立分流与严格 US 白名单（2026-11-14）

- `custom-google.list` 独立承载 Google / Gemini / AI Studio / Antigravity（AGY）/ Code Assist，以及登录、公共静态资源和 YouTube。
- 原 `custom-ai.list` 的 Google/Gemini/Antigravity 关键字及 DeepMind 规则已迁出；`custom-us.list` 的 `i.ytimg.com` 已由新列表的 `ytimg.com` 覆盖。
- Surge 引用：`RULE-SET,https://cdn.jsdelivr.net/gh/yeafel/surge-list@master/custom-google.list,US,update-interval=86400`。放在广告拦截之后、其他自定义策略和通用 AI/global 列表之前。
- Google 与其他需要美国出口的服务共用严格筛选的 `US`：四机场子组组成 fallback；只允许已测美国出口，不额外建立 AGY/JP 专用组。其他 VPN（新加坡/香港）保持独立。
- 节点名称或 IP 国家不保证 Gemini / Antigravity 解锁；账号地区、资格、Google 对 IP 的判断仍需实际登录验证。

仅限个人研究使用。

## Clash / Mihomo

规则可直接复用时使用 `classical/text`；Sukka 使用作者官方 Clash 资源，自有广告列表仅生成必要兼容层。详见 [clash/README.md](clash/README.md)。本仓库不包含真实机场订阅或用户配置。

## 规则维护说明

- 根目录 `.list` 文件作为 Surge 远程 `RULE-SET` 使用，列表内只保留规则声明，不在规则行内追加策略；`IP-CIDR`/`IP-CIDR6` 可保留 `no-resolve` 参数。
- 策略由订阅方在 Surge 配置的 `RULE-SET` 行指定，例如将 `adblock.list` 指定为 `REJECT`，将 `DIRECT.list` 指定为 `DIRECT`。
- 维护规则时需要去除同一列表内的重复项，并优先避免通用策略列表与专用策略列表之间出现同一域名造成前置规则遮蔽；同策略拦截库或共享 CDN 可按场景保留。
- 当前仅保留 `dfcf.sgmodule` 作为独立重写模块，其余规则以远程 `.list` 方式维护。

## Loon VLESS Reality 订阅解析器

用于处理机场按 `User-Agent` 返回空订阅、但使用 `v2ray` 或 `Shadowrocket` 可以获取 Base64 VLESS Reality 节点的情况。插件兼容标准 VLESS URI 和 Shadowrocket Base64 VLESS URI，不会保存或上传订阅地址、UUID、公钥等信息；订阅地址由 Loon 在刷新时传给本地脚本。

在 Loon 3.5.0(969) 或以上版本中添加以下插件：

```text
https://raw.githubusercontent.com/yeafel/surge-list/master/loon-vless-reality-parser.plugin
```

编辑节点订阅并选择 `VLESS Reality 订阅解析器`。默认参数通常无需修改；插件目前仅转换 `VLESS + TCP/RAW + Reality` 节点，其他协议和传输方式会被忽略并写入 Loon 日志。

本地验证：

```bash
node tests/loon-vless-reality-parser.test.js
```

## 2026-06-14 核查记录

- `Proxy.list`：删除重复规则、修正逗号后空格、统一 `bing` 关键字大小写，并移除已由 `DIRECT.list` 前置覆盖的 Microsoft 与 Apple TestFlight 规则。
- `openAI.list`：删除重复 `gemini` 与 `openaiapi-site.azureedge.net`，修正 `perplexity`、`oaistatic.com` 拼写，并补充 `chatgpt.com`。
- `DIRECT.list`：删除重复直连规则，去除被 `alicdn.com` 覆盖的 `appdownload.alicdn.com`，并移除会遮蔽广告拦截 URL 规则的 `snssdk.com`。
- `adblock.list`：删除重复广告域名，将误写成 `DOMAIN-SUFFIX` 的小红书广告 URL 改为 `URL-REGEX`，并移除远程规则集内不应内联的 `REJECT` 策略字段。
- 补充核查：移除已废弃 `.sgmodule` 的文档引用，修正 `telegram.list` 的 `no-resolve` 拼写和重复 CIDR，清理 `XPTV.list` 行内策略字段，并移除通用列表中会遮蔽专用列表的交叉重复项。

## 2026-11-14 核查记录

- 新增 `custom-direct.list` / `custom-proxy.list` / `custom-us.list`：把 Surge 主配置里 49 条自定义规则按策略拆分外置，主配置对应位置改为 3 条 `RULE-SET`（同一位置、同一策略，行为等价）。
- `adblock.list`：唯一的 `IP-CIDR` 规则补 `no-resolve`，避免它作为第一条规则对所有域名请求触发 DNS 解析。
- `openAI.list`：删除被同文件更宽规则覆盖的 `perplexity.ai`、`stripe.com`、`ingest.sentry.io` 三条冗余记录。
- 交叉检查：各列表间无「同域名不同策略」冲突，也无关键字规则遮蔽其他列表域名的情况。

## 自定义规则（2026-11-14）
- `openAI.list` 重命名为 `custom-ai.list`（原有 OpenAI/ChatGPT 依赖域名保留），并补充 Gemini（gemini/aistudio/makersuite/generativelanguage/bard/deepmind）与 Google Antigravity / Code Assist（antigravity、cloudcode-pa、cloudaicompanion）域名；订阅方需把 `RULE-SET` 路径同步改为 `custom-ai.list`。

- `custom-direct.list` / `custom-proxy.list` / `custom-us.list`：把原先写在 Surge 主配置 `[Rule]` 里的自定义规则按目标策略拆分，主配置只保留 3 条 `RULE-SET`。
- 拆分为行为等价迁移：迁移前做过交叉检查，49 条规则中不存在「同域名不同策略」或「关键字遮蔽其他规则」的情况。
- 新增/修改规则时：只需改对应 `.list`，不要在规则行里写策略（策略由订阅方 `RULE-SET` 行指定）。

## 2026-12-21 历史记录（旧配置）

- 新增 `custom-meta.list`：统一外置 Meta / Facebook / Muse 全系产品规则（含 `DOMAIN-KEYWORD,meta` 兜底 `meta.com` / `meta.ai` / `metaaivm.com` 等 Muse Secure VM 基础设施，精确 `DOMAIN-SUFFIX,muse.ai` 承载 Meta Muse 入口与 API，以及 Facebook、Messenger、Instagram、Threads、Oculus、Workplace、WhatsApp）。
- Loon / Surge 引用：`https://cdn.jsdelivr.net/gh/yeafel/surge-list@master/custom-meta.list`（策略 `US`，置于 `Google-US` 之后、`Custom-US` / `skk-Global` 之前）。
- `custom-us.list`：移除已由 `custom-meta.list` 统一承载的 `DOMAIN-KEYWORD,facebook`，消除跨列表重复；移除被广告插件拦截的遥测域名 `api.lab.amplitude.com`。
- 跨列表冲突与误杀治理：`DIRECT.list` 移除与 `Custom-Proxy`/`Stock` 矛盾的 `DOMAIN-KEYWORD,lbkrs`；`Proxy.list` 移除被前置 `US` 规则遮蔽的死规则 `adobe` 与 `www.recaptcha.net`；`custom-direct.list` 移除广告/追踪域 `lianmengapi.snssdk.com`、`tracking.miui.com`；`adblock.list` 移除易误杀合法接口的过宽关键字 `usage`、`tracking`、`crashlytics`，并同步重建 `clash/adblock.list`。
