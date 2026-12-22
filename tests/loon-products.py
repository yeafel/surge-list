"""Offline first-match checks for the shared product and fallback lists."""
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "loon" / "products"
order = "reject meta openai google x anthropic us priority-proxy direct ai global proxy telegram".split()
rules = {}
for group in order:
    for line in (folder / (group + ".list")).read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        kind, key, *_ = line.split(",")
        assert (kind, key) not in rules, (group, line)
        rules[kind, key] = group


def match(host):
    for (kind, key), group in rules.items():
        if ((kind == "DOMAIN" and host == key) or
                (kind == "DOMAIN-SUFFIX" and (host == key or host.endswith("." + key))) or
                (kind == "DOMAIN-KEYWORD" and key in host)):
            return group


cases = {
    "meta": "muse.ai hatch.metaaivm.com auth.meta.com accountscenter.meta.com agent.meta.ai gateway.meta.ai edge-chat.meta.ai s.metaaiusercontent.com s.ecto1usercontent.com meta-agents-apps.workers.dev graph.facebook.com static.xx.fbcdn.net instagram.com threads.net whatsapp.com",
    "openai": "chatgpt.com auth.openai.com api.openai.com codex.openai.com sora.com chat.com files.oaiusercontent.com cdn.oaistatic.com api.oaistatsig.com cdn.openaimerge.com",
    "google": "gemini.google.com antigravity.google cloudcode-pa.googleapis.com aistudio.google.com youtube.com",
    "x": "x.com abs.twimg.com t.co twitter.com accounts.x.ai grok.com assets.grokusercontent.com",
    "anthropic": "claude.ai api.anthropic.com bridge.claudeusercontent.com",
    "priority-proxy": "github.com api.github.com",
    "global": "metamask.io metacritic.com cloudflare-dns.com",
    "ai": "opencode.ai challenges.cloudflare.com",
}
for group, hosts in cases.items():
    for host in hosts.split():
        assert match(host) == group, (host, match(host), group)
print(len(rules), "rules,", sum(len(v.split()) for v in cases.values()), "cases passed")
