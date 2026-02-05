# AI Digest

Automated daily digest of AI/GenAI news delivered to Telegram. Aggregates content from multiple sources, filters for relevance, generates summaries using a local LLM, and sends a formatted digest.

## Features

- **Multi-source ingestion**: Hacker News, Reddit, Medium, Product Hunt, Indie Hackers
- **Smart filtering**: Keyword-based prefiltering + LLM evaluation for relevance
- **AI summaries**: Structured summaries with bullet points, "why it matters", and audience targeting
- **Telegram delivery**: Formatted HTML messages with article links
- **Local LLM**: Uses Ollama (no API costs)

## Sample Output

```
🧠 GENAI Daily Digest — 2026-02-05
────────────────────

🔹 GPT-5.2 and GPT-5.2-Codex are now 40% faster
👨‍💻 For Developers

• GPT-5.2 leverages improved parallelization techniques
• The new Codex model incorporates a novel attention mechanism
• These advancements enable more efficient language generation

💡 Why it matters: This speed boost enables developers to integrate 
large-scale language models into their applications.

🔗 Read more

────────────────────
```

## Setup

### 1. Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai/) running locally with a model (e.g., `llama3:8b-instruct-q4_K_M`)
- Telegram bot token (from [@BotFather](https://t.me/botfather))

### 2. Install dependencies

```bash
cd AI_Digest
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

### 3. Configure environment

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Telegram Bot (required)
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Ollama (adjust if needed)
OLLAMA_MODEL=llama3:8b-instruct-q4_K_M

# Digest settings
GENAI_MAX_ITEMS_TO_EVALUATE=8
GENAI_MAX_DIGEST_ITEMS=6
```

### 4. Get your Telegram Chat ID

1. Message your bot
2. Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
3. Find `"chat":{"id":123456789}` - that's your chat ID

## Usage

### Run the pipeline

```bash
python -m src.cli.main
```

Output:
```
========================================
GENAI DIGEST PIPELINE
========================================
[Phase 1/5] Setting up database...
[Phase 2/5] Ingesting news from sources...
  → 156 items (hackernews:24, reddit:132)
[Phase 3/5] Filtering & evaluating items...
  → Prefilter: 199 → 38 items
  → Evaluated 8 items, kept 6
[Phase 4/5] Generating digest summaries...
  → Generated 6 summaries
[Phase 5/5] Sending to Telegram...
  → Saved: telegram_message_2026-02-05.txt
  → Telegram: sent
========================================
PIPELINE COMPLETE in 5m 23s ✅
========================================
```

### Schedule daily runs

**Windows (Task Scheduler):**
```
schtasks /create /tn "AI_Digest" /tr "python -m src.cli.main" /sc daily /st 08:00
```

**Linux/Mac (cron):**
```bash
crontab -e
# Add: 0 8 * * * cd /path/to/AI_Digest && python -m src.cli.main
```

## Project Structure

```
AI_Digest/
├── .env                 # Configuration (secrets)
├── .env.example         # Template
├── requirements.txt     # Dependencies
├── data/
│   ├── intelligence.db  # SQLite database
│   ├── digest_*.json    # Generated digests
│   └── telegram_message_*.txt  # Sent messages
├── logs/
│   └── app.log          # Application logs
└── src/
    ├── cli/main.py      # Entry point
    ├── models/          # Data models
    ├── services/        # Core services (DB, LLM, Telegram)
    ├── tools/           # Source adapters, message builder
    └── workflows/       # Pipeline steps
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_MODEL` | Ollama model name | `llama3:8b-instruct-q4_K_M` |
| `GENAI_MAX_ITEMS_TO_EVALUATE` | Items sent to LLM for evaluation | `8` |
| `GENAI_MAX_DIGEST_ITEMS` | Max items in final digest | `6` |
| `GENAI_MIN_DIGEST_ITEMS` | Min items (uses top engagement as fallback) | `5` |
| `TELEGRAM_ENABLED` | Enable/disable Telegram | `true` |

## Data Sources

| Source | Content | API |
|--------|---------|-----|
| Hacker News | Tech news, discussions | Public JSON |
| Reddit | r/MachineLearning, r/LocalLLaMA, etc. | Public JSON |
| Medium | AI/ML tagged articles | RSS |
| Product Hunt | New products | GraphQL (requires token) |
| Indie Hackers | Startup discussions | JSON feed |

## License

MIT
