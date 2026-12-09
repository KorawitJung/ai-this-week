"""Settings shared by every pipeline step. Edit word lists here, not in the steps."""

from __future__ import annotations

import os
from pathlib import Path
from zoneinfo import ZoneInfo

CODE = Path(__file__).resolve().parent.parent
# AITW_ROOT points the data folders elsewhere (tests). The web/ templates always come from the code.
ROOT = Path(os.environ.get("AITW_ROOT") or CODE)
DATA = ROOT / "data"
TRENDS_DIR = DATA / "trends"          # one Google Trending snapshot per Bangkok day, committed
WEEKS_DIR = DATA / "weeks"            # computed weekly stats, one file per Sunday
CONTENT = ROOT / "content" / "top5"   # the human-approved Top 5, one file per Sunday
WEB = CODE / "web"
SITE = ROOT / "site"                  # build output, never committed

BKK = ZoneInfo("Asia/Bangkok")

# Sources. Each can be pointed at a local copy for tests and offline runs.
ARCHIVE_API = os.environ.get("AITW_ARCHIVE_API", "https://korawitjung.github.io/ai-news-archive-site/api")
TRENDS_RSS = os.environ.get("AITW_TRENDS_RSS", "https://trends.google.com/trending/rss?geo=TH")
TRENDS_HISTORY_CSV = os.environ.get(
    "AITW_TRENDS_CSV",
    "https://raw.githubusercontent.com/KorawitJung/thai-trends-dashboard/main/data/rss_history.csv",
)
USER_AGENT = "ai-this-week (+https://github.com/KorawitJung)"

HEADLINE_DAYS = 35   # how far back data/headlines.json reaches (this week, last week, and spare)
TREND_DAYS = 120     # how far back data/thai-trends.json reaches

# Stacking order of the topic chart. Same names as the AI Daily archive. General is the grey "other".
CATEGORIES = ("Business", "Models & Research", "Policy & Society", "Products",
              "Health & Science", "Chips & Hardware", "Thailand", "General")

# Names counted in "who made the news". Each entry: display name -> words that count as a mention.
# Matching is case-insensitive on whole words, so "Meta" does not match "metal".
PLAYERS = {
    "OpenAI": ["openai", "chatgpt", "sam altman", "sora"],
    "Google": ["google", "gemini", "deepmind", "alphabet", "nano banana"],
    "Anthropic": ["anthropic", "claude"],
    "Nvidia": ["nvidia", "jensen huang"],
    "Microsoft": ["microsoft", "copilot"],
    "Meta": ["meta", "instagram", "facebook", "whatsapp", "llama"],
    "Apple": ["apple", "siri", "iphone"],
    "Amazon": ["amazon", "aws", "alexa"],
    "xAI / Grok": ["xai", "grok", "elon musk", "musk"],
    "DeepSeek": ["deepseek"],
    "TSMC": ["tsmc"],
    "Huawei": ["huawei"],
    "Alibaba / Qwen": ["alibaba", "qwen"],
    "Mistral": ["mistral"],
    "Perplexity": ["perplexity"],
    "Samsung": ["samsung"],
}

# A Thai trending search counts as "AI touched it" when the term or Google's linked headline has one of these.
AI_WORDS = [
    "ai", "เอไอ", "ปัญญาประดิษฐ์", "chatgpt", "openai", "gemini", "claude", "anthropic", "copilot",
    "grok", "deepseek", "nvidia", "jensen huang", "deepfake", "ดีพเฟค", "chatbot", "แชทบอท",
    "machine learning", "llm", "midjourney", "sora", "nano banana", "perplexity", "data center",
    "ดาต้าเซ็นเตอร์", "chip", "ชิป",
]

# Topics the owner keeps off the site. A Top 5 item that mentions one fails the check,
# and a Thai trending search that mentions one is never shown.
BLOCKED_WORDS = [
    "นายกรัฐมนตรี", "นายกฯ", "พรรค", "เลือกตั้ง", "ส.ส.", "สส.", "ส.ว.", "รัฐสภา", "ครม.",
    "รัฐบาลไทย", "ฝ่ายค้าน", "ประชาชน party", "เพื่อไทย", "ภูมิใจไทย", "พลังประชารัฐ", "ก้าวไกล",
    "ประชาธิปัตย์", "รวมไทยสร้างชาติ", "ทักษิณ", "แพทองธาร", "อนุทิน", "ประยุทธ์", "เศรษฐา",
    "ม.112", "มาตรา 112", "รัฐประหาร", "thai election", "thai parliament", "thai prime minister",
    "pheu thai", "bhumjaithai", "move forward", "people's party", "thaksin", "paetongtarn", "anutin",
    "หวย", "สลากกินแบ่ง", "เลขเด็ด",
]

# Money talk is allowed only with a visible warning. An item with any of these must set "money": true.
MONEY_WORDS = [
    "หุ้น", "stock", "shares", "ipo", "crypto", "คริปโต", "bitcoin", "บิทคอยน์", "btc", "ethereum",
    "nasdaq", "dow", "set index", "ดัชนี", "ตลาดหลักทรัพย์", "ลงทุน", "invest", "valuation", "มูลค่าตลาด",
]
