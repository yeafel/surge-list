# Clash / Mihomo 兼容规则

适用于支持 VLESS / Reality 的 Mihomo（Clash.Meta）内核；不保证旧经典 Clash 支持。节点订阅直接使用机场原生输出，**不经过本仓库转换**。真实机场 URL、认证、节点配置不发布到此仓库。

## 最少维护方案

- `custom-google.list`、`custom-ai.list`、`custom-us.list`、`custom-direct.list`、`custom-proxy.list` 等本来兼容的根目录列表，直接以 `behavior: classical` + `format: text` 引用。无需复制全部列表或改为 YAML。
- Sukka 的规则优先使用其官网目录已经发布的 `https://ruleset.skk.moe/Clash/…/*.txt`；不在此镜像维护第三方列表。当前对应 direct/ai/global 官方产物已省略其不支持的 URL/UA 条件。
- 本目录只为自有 `adblock.list` 生成薄兼容版：`clash/adblock.list`。它保留支持规则的原文、参数和顺序，省略 URL-REGEX / USER-AGENT；**绝不扩大成整域拦截**。
- 每条省略记录及输入输出 SHA256 见 `adblock-manifest.json`。不支持规则只代表路由核心能力差异，不表示这些 URL 无害。

## 使用

```yaml
rule-providers:
  yeafel-adblock:
    type: http
    behavior: classical
    format: text
    url: https://cdn.jsdelivr.net/gh/yeafel/surge-list@master/clash/adblock.list
    path: ./ruleset/surge-sync/adblock.list
    interval: 86400
  custom-google:
    type: http
    behavior: classical
    format: text
    url: https://cdn.jsdelivr.net/gh/yeafel/surge-list@master/custom-google.list
    path: ./ruleset/surge-sync/custom-google.list
    interval: 86400
rules:
  - RULE-SET,yeafel-adblock,REJECT
  - RULE-SET,custom-google,US
  # 其余源列表按实际配置顺序插入，Google/AI先于global。
  - MATCH,DIRECT
```

策略在主 rules 中指定，不能把 MATCH、RULE-SET、SUB-RULE 或策略字段放进 classical provider 内容。`no-resolve` 作为 IP 规则选项保留。进程规则可以解析不代表所有 iOS 外壳能提供进程信息。

## 生成与检查

```sh
python3 scripts/build-clash-adblock.py
python3 scripts/build-clash-adblock.py --check
python3 tests/build-clash-adblock.test.py
```

先修改唯一源 `adblock.list`，再运行生成器并提交产物；不要手工编辑生成版。本脚本不联网、不接触节点订阅，遇到未经审查的规则类型就报错阻止生成。没有自动定时提交任务；上游资源是否更新与客户端 interval 不应混为一谈。

配置文件中必须另外设置严格 US 白名单与原生 proxy-providers。白名单应依据实际出口及 Google 地区实测，不按旗帜或“美国”字样泛选。新节点/改名/换出口后重新核查。不能用网页200或country信号代替账号真实模型回复。

Surge 的 JS、Panel、MITM、URL Rewrite 和 `smart` 不由 Mihomo 路由核心直接承接，不能原样复制。使用原生 url-test/fallback 时要单独验证空组不会回退为 DIRECT/COMPATIBLE。
