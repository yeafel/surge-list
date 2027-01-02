"""Test generated subscriptions in the actual client order. Offline, stdlib only."""
import ipaddress
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest

root = Path(__file__).resolve().parents[1]
build = runpy.run_path(str(root / "scripts/build-loon.py"))
src, dist = root / "rules/src", root / "rules/dist"
order = ["reject", "meta", "telegram", "openai", "google-media", "google", "x", "anthropic", "us", "direct", "stock", "vpn"]
cases = {
    "meta": "muse.ai api.muse.ai hatch.metaaivm.com auth.meta.com accountscenter.meta.com agent.meta.ai gateway.meta.ai edge-chat.meta.ai shortwave.meta.ai s.metaaiusercontent.com s.ecto1usercontent.com meta-agents-apps.workers.dev graph.facebook.com static.xx.fbcdn.net instagram.com threads.net whatsapp.com",
    "openai": "chatgpt.com auth.openai.com api.openai.com codex.openai.com sora.com chat.com files.oaiusercontent.com cdn.oaistatic.com api.oaistatsig.com cdn.openaimerge.com",
    "google-media": "youtube.com music.youtube.com photos.google.com lh3.googleusercontent.com",
    "google": "gemini.google.com gemini.google antigravity.google antigravity-unleash.goog cloudcode-pa.googleapis.com daily-cloudcode-pa.googleapis.com aistudio.google.com ai.google.dev www.google.com.hk www.google.co.jp accounts.google.com googleusercontent.com",
    "x": "x.com abs.twimg.com t.co twitter.com accounts.x.ai grok.com assets.grokusercontent.com",
    "anthropic": "claude.ai api.anthropic.com bridge.claudeusercontent.com",
    "us": "project-indigo-production.s3.amazonaws.com opencode.ai openrouter.ai api.openrouter.ai www.openrouter.ai api.cursor.com api2.cursor.sh api3.cursor.sh cursorvm.com pod.test.cursorvm.com cursor.com api.groq.com perplexity.ai poe.com gateway.ai.cloudflare.com api.jetbrains.ai",
    "telegram": "api.telegram.org t.me web.telegram.org cdn-telegram.org tx.me",
    "stock": "futunn.com api.futunn.com futu.hk moomoo.com moomoo.com.hk open.longbridge.com quote.longbridge.global longbridge.hk longbridge.sg lbkrs.com itiger.com schwab.com schwab.com.hk",
    "vpn": "koreanpornmovie.com cdn.koreanpornmovie.com www.javrate.com son.zhiaon.top media.xnmediaserver.com xnmediaserver.com media.xnmedias.com xnmedias.com x1.i.lencr.org crl.x1.i.lencr.org aplovesoon.com cdn.aplovesoon.com s3.amazonaws.com other.s3.amazonaws.com sub.project-indigo-production.s3.amazonaws.com github.com api.github.com api.githubcopilot.com metamask.io metacritic.com cloudflare-dns.com challenges.cloudflare.com api.stripe.com m.stripe.network api.sentry.io cdn.workos.com forwarder.workos.com auth0.com api.intercom.io api.statsigapi.net api.mistral.ai api.cohere.ai api.cohere.com api.replicate.com api.together.xyz api.fireworks.ai api.minimax.io api.dify.ai hf.co huggingface.co api.moonshot.ai qwen.ai kimi.ai openxla.org docker.io reddit.com example.ai example.hk",
    "direct": "segmentfault.com ark.cn-beijing.volces.com developer.volces.com open.bigmodel.cn api.deepseek.com api.moonshot.cn api.siliconflow.cn kimi.com doubao.com apple.com api.xiaomimimo.com lody.ai metadata.google.internal",
    "reject": "ad.doubleclick.net ads.openx.net openx.com adservice.google.com",
    None: "sub.www.javrate.com javrate.com sub.son.zhiaon.top zhiaon.top x2.i.lencr.org notxnmedias.com cursorless.org cursorvm.com.example openxcell.com notstripe.example github.example google.example appview.example segment.example chatgpt.com.example notopenai.com bing.example",
}
telegram = set("""91.108.56.0/22 91.108.4.0/22 91.108.8.0/22 91.108.16.0/22
91.108.12.0/22 149.154.160.0/20 91.105.192.0/23 91.108.20.0/22 185.76.151.0/24
2001:b28:f23d::/48 2001:b28:f23f::/48 2001:67c:4e8::/48 2001:b28:f23c::/48 2a0a:f280::/32""".split())


class Routing(unittest.TestCase):
    def test_reproducible(self):
        outputs = build["compile_lists"](src)
        self.assertEqual(list(outputs), order)
        self.assertEqual({p.stem for p in dist.glob("*.list")}, set(order))
        for group in order:
            self.assertEqual(outputs[group], (dist / (group + ".list")).read_text())

    def test_domains(self):
        rules = []
        for group in order:
            for line in build["read"](dist / (group + ".list")):
                kind, value = line.split(",", 1)
                if kind.startswith("DOMAIN"):
                    rules.append((kind, value, group))
        for expected, hosts in cases.items():
            for host in hosts.split():
                with self.subTest(host=host):
                    actual = next((g for k, v, g in rules if
                                   (k == "DOMAIN" and host == v) or
                                   (k == "DOMAIN-SUFFIX" and (host == v or host.endswith("." + v))) or
                                   (k == "DOMAIN-KEYWORD" and v in host)), None)
                    self.assertEqual(actual, expected)

    def test_telegram(self):
        nets = [ipaddress.ip_network(x.split(",")[1]) for x in build["read"](dist / "telegram.list")
                if x.startswith("IP-CIDR")]
        self.assertCountEqual(map(str, nets), telegram)
        for addr in ("5.28.195.2", "91.108.200.1", "109.239.140.1", "95.161.64.1"):
            self.assertFalse(any(ipaddress.ip_address(addr) in net for net in nets))

    def test_invalid_sources_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d) / "src"
            shutil.copytree(src, tmp)
            for group, bad in (("reject", "DOMAIN-KEYWORD,openx"), ("vpn", "DOMAIN-KEYWORD,segment"),
                               ("us", "DOMAIN-SUFFIX,chatgpt.com"), ("reject", "URL-REGEX,["),
                               ("telegram", "IP-CIDR,5.28.194.0/22,no-resolve"),
                               ("telegram", "IP-CIDR,91.108.0.0/16,no-resolve"),
                               ("telegram", "IP-CIDR6,149.154.160.0/20,no-resolve")):
                with self.subTest(rule=bad):
                    p = tmp / (group + ".list")
                    original = p.read_text()
                    p.write_text(original + bad + "\n")
                    try:
                        with self.assertRaises(ValueError):
                            build["compile_lists"](tmp)
                    finally:
                        p.write_text(original)

    def test_no_broad_ad_patterns(self):
        rows = build["read"](dist / "reject.list")
        self.assertFalse(any(line.startswith("DOMAIN-KEYWORD,") for line in rows))
        for path in ("security", "accountListData", "phpui2", "keepcdn", "functionId=start"):
            self.assertNotIn(path, "\n".join(rows))


if __name__ == "__main__":
    print(sum(len(v.split()) for v in cases.values()), "domain probes")
    unittest.main()
