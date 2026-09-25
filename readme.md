# 🗞️ Daily AI Digest

An **autonomous AI-powered newsletter agent** that crawls 27+ sources across the AI ecosystem every day, intelligently ranks and curates the most important stories, and delivers a beautifully formatted HTML email digest straight to your inbox.

Built with **LangGraph** for orchestration and **Ollama (Llama 3.1)** for local LLM inference — no cloud API costs for ranking and summarization.

---

## ✨ Features

| Feature | Description |
|---|---|
| **27+ Data Sources** | RSS feeds from OpenAI, Google DeepMind, Hugging Face, NVIDIA, Microsoft Research, Apple ML, arXiv, TechCrunch, VentureBeat, MIT Tech Review, and more |
| **GitHub Trending** | Scrapes today's trending repositories using Playwright for accurate, JS-rendered content |
| **Hugging Face Trending** | Scrapes trending models with download and like counts via headless browser |
| **arXiv Papers** | Fetches the latest papers across 7 categories: AI, Machine Learning, NLP, Computer Vision, Robotics, Information Retrieval, and Statistical ML |
| **Two-Stage Ranking** | Heuristic scoring (source weight, freshness, keywords, popularity) followed by LLM-based editorial ranking |
| **LLM-Powered Insights** | Local Llama 3.1 via Ollama generates editorial insights, executive summaries, and per-item commentary |
| **Beautiful HTML Emails** | Botanical-themed, responsive email template with featured stories, impact badges, and call-to-action buttons |
| **SQLite Persistence** | All ranked items are stored in a local SQLite database for history and deduplication |
| **Deduplication** | Source + URL based deduplication ensures no repeated items across runs |
| **Multi-Recipient Support** | Send the digest to multiple recipients via a simple text file |
| **Async Fetching** | All RSS feeds and web scraping run concurrently via `asyncio.gather` for fast data collection |
| **Systemd Scheduling** | Ready-to-use systemd timer configuration for fully automated weekday delivery |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        LangGraph Pipeline                       │
│                                                                 │
│  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌──────────┐   ┌──────┐
│  │  FETCH  │──▶│  CLEAN  │──▶│  RANK   │──▶│SUMMARIZE │──▶│EMAIL │
│  └─────────┘   └─────────┘   └─────────┘   └──────────┘   └──────┘
│       │                           │              │                 │
│  27+ sources              Heuristic +        Ollama            Gmail │
│  (RSS + Scraping)          LLM Rank        Llama 3.1          SMTP  │
│                               │                                    │
│                          SQLite DB                                  │
└─────────────────────────────────────────────────────────────────┘
```

The pipeline is a **linear directed graph** built with LangGraph's `StateGraph`. Each node transforms a shared `DigestState` dictionary and passes it forward.

---

## 🔄 Workflow — Step by Step

### 1. **Fetch** — Data Collection

The agent concurrently scrapes data from four source categories:

- **Blog RSS Feeds (20 feeds):** OpenAI, Google AI, Google DeepMind, Microsoft Research, NVIDIA, Hugging Face, Apple ML, AWS AI, TechCrunch, VentureBeat, MIT Tech Review, BAIR, LangChain, Modal, Replicate, Cloudflare, Docker, Amazon Science, Papers With Code
- **arXiv RSS Feeds (7 feeds):** cs.AI, cs.LG, cs.CL, cs.CV, cs.RO, cs.IR, stat.ML
- **GitHub Trending:** Top 10 trending repositories (scraped via Playwright headless browser)
- **Hugging Face Trending:** Top 10 trending models (scraped via Playwright headless browser)

All fetchers run in parallel using `asyncio.gather` with exception handling — if one source fails, the rest continue.

### 2. **Clean** — Deduplication

Removes duplicate items based on a composite key of `(source, url)`. This ensures the same article from the same source never appears twice, even across multiple runs.

### 3. **Rank** — Two-Stage Intelligent Ranking

#### Stage A: Heuristic Scoring

Every item receives a numerical score based on:

| Signal | How It's Scored |
|---|---|
| **Source Authority** | Weighted 6–10 per source (e.g., OpenAI/DeepMind = 10, VentureBeat = 6) |
| **Freshness** | 5 points for today, 4 for yesterday, 3 for ≤3 days, 2 for ≤7 days, 0 otherwise |
| **Keyword Relevance** | Configurable weights for terms like "GPT" (5), "agent" (5), "multimodal" (4), "RAG" (3), etc. |
| **Popularity** | GitHub stars are parsed and scored (1 point per 1,000 stars, capped at 5) |
| **Content Richness** | +2 if the item has a summary, +1 if it has authors |

Items are sorted by score in descending order.

#### Stage B: LLM Editorial Ranking

The top heuristic-ranked candidates (15 news, 10 repos, 10 models) are sent to a **local Llama 3.1** model running on Ollama. The LLM acts as an AI Editor that evaluates items based on:

- Technical significance
- Industry impact
- Research novelty

The LLM returns a structured JSON response selecting exactly **10 news items, 5 repos, and 5 models**. A fallback mechanism fills in remaining slots from the heuristic candidates if the LLM under-selects.

All final ranked items are **persisted to the SQLite database**.

### 4. **Summarize** — LLM-Powered Editorial Content

The selected items are sent to Ollama (Llama 3.1 in JSON mode) which generates:

- **Subtitle:** A one-line editorial summary of the day's AI landscape
- **Executive Summary:** 3 bullet points highlighting the biggest developments
- **News Insights:** Per-article "why it matters" explanation and impact rating (High/Medium/Low)
- **Repo Insights:** One-sentence purpose description for each repository
- **Model Insights:** One-sentence description of what makes each model interesting

These insights are rendered into a **responsive HTML email template** with a botanical design aesthetic featuring:
- Featured story highlighting with gold accent borders
- Impact badges (High/Medium/Low)
- "Read Article →" / "View Repository →" / "View Model →" call-to-action buttons
- Clean typography using Georgia and Helvetica

### 5. **Email** — SMTP Delivery

The HTML digest is sent via **Gmail SMTP** (port 587, STARTTLS) to all recipients listed in `receivers.txt`. Each recipient receives an individual email for proper delivery and tracking.

---

## 📁 Project Structure

```
dailydigest/
├── run_daily.py                          # Entry point — runs the full pipeline
├── requirements.txt                      # Python dependencies
├── .env.example                          # Environment variable template
├── langgraph.json                        # LangGraph configuration
├── HOW_TO_RUN.txt                        # Systemd scheduling guide
│
├── digest_agent/
│   ├── __init__.py
│   ├── agent.py                          # LangGraph StateGraph definition
│   │
│   └── utils/
│       ├── state.py                      # DigestState TypedDict schema
│       ├── nodes.py                      # Pipeline node functions (fetch, clean, rank, summarize, email)
│       ├── fetchers.py                   # Async data fetchers (RSS, GitHub, Hugging Face)
│       ├── tools.py                      # Deduplication utility
│       ├── storage.py                    # SQLAlchemy models + SQLite repository
│       ├── summarizer.py                 # LLM summarization + HTML email template
│       ├── emailer.py                    # Gmail SMTP sender
│       ├── receivers.txt                 # Recipient email list (gitignored)
│       ├── recievers.example             # Example template for receivers.txt
│       │
│       └── ranking/
│           ├── __init__.py
│           ├── heuristic_ranking_tool.py # Heuristic scoring engine
│           ├── llm_ranker.py             # LLM-based editorial ranker
│           ├── prompt.py                 # System prompt for the LLM Editor
│           └── schema.py                 # Pydantic schema for ranked output
│
├── data/
│   └── digest.db                         # SQLite database (auto-created)
│
└── output/
    └── logs/                             # Runtime logs
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Ollama** installed and running with the `llama3.1` model pulled
- **Playwright** browsers installed
- A **Gmail account** with [2-Step Verification](https://myaccount.google.com/security) enabled and an [App Password](https://myaccount.google.com/apppasswords) generated

### 1. Clone the Repository

```bash
git clone https://github.com/hamzakpitolwala/dailydigest.git
cd dailydigest
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

Playwright is used to scrape JavaScript-rendered pages (GitHub Trending, Hugging Face Trending):

```bash
playwright install chromium
```

### 5. Set Up Ollama

Make sure Ollama is installed and the Llama 3.1 model is available:

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh

# Pull the model
ollama pull llama3.1
```

### 6. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
HUGGINGFACEHUB_API_TOKEN = "<YOUR HUGGINGFACEHUB_API_TOKEN>"
GMAIL_USER = "<YOUR GMAIL_USER>"
GMAIL_APP_PASSWORD = "<YOUR GMAIL_APP_PASSWORD>"
EMAIL_TO = "<YOUR EMAIL_TO>"
```

| Variable | Description |
|---|---|
| `HUGGINGFACEHUB_API_TOKEN` | Your Hugging Face API token (for HuggingFace Endpoint fallback) |
| `GMAIL_USER` | Your full Gmail address (e.g., `you@gmail.com`) |
| `GMAIL_APP_PASSWORD` | A 16-character App Password from Google (not your regular password) |
| `EMAIL_TO` | Default recipient email address |

### 7. Configure Recipients

Create a `receivers.txt` file in `digest_agent/utils/`:

```bash
cp digest_agent/utils/recievers.example digest_agent/utils/receivers.txt
```

Add one email address per line:

```
alice@example.com
bob@example.com
charlie@example.com
```

### 8. Run the Digest

```bash
python run_daily.py
```

The pipeline will:
1. Fetch from all 27+ sources concurrently
2. Deduplicate items
3. Apply heuristic + LLM ranking
4. Generate an HTML email with editorial insights
5. Send it to all recipients
6. Save `result.json` with the full pipeline output

---

## ⏰ Automated Scheduling (Linux)

The project includes a complete systemd timer setup for automated weekday delivery at 10:00 AM.

### Create the Runner Script

```bash
mkdir -p ~/scripts
cat > ~/scripts/dailyaidigest.sh << 'EOF'
#!/bin/bash
set -e

PROJECT_DIR="/path/to/dailydigest"
VENV="$PROJECT_DIR/.venv"
LOCK_DIR="$HOME/.local/state/dailydigest"
TODAY_LOCK="$LOCK_DIR/$(date +%F).lock"
RUNTIME_LOCK="/tmp/dailydigest.lock"

mkdir -p "$LOCK_DIR"

# Already ran today?
if [ -f "$TODAY_LOCK" ]; then
    echo "Already executed today."
    exit 0
fi

(
    flock -n 9 || exit 0
    source "$VENV/bin/activate"
    cd "$PROJECT_DIR"
    python run_daily.py
    touch "$TODAY_LOCK"
) 9>"$RUNTIME_LOCK"

# Keep only the last 30 days of lock files
find "$LOCK_DIR" -type f -mtime +30 -delete
EOF

chmod +x ~/scripts/dailyaidigest.sh
```

### Create the Systemd Service

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/dailyaidigest.service << EOF
[Unit]
Description=Run Daily AI Digest Script

[Service]
Type=oneshot
ExecStart=$HOME/scripts/dailyaidigest.sh
WorkingDirectory=$HOME
EOF
```

### Create the Timer

```bash
cat > ~/.config/systemd/user/dailyaidigest.timer << 'EOF'
[Unit]
Description=Run Daily AI Digest every weekday at 10:00

[Timer]
OnCalendar=Mon..Fri 10:00
Persistent=true
RandomizedDelaySec=300

[Install]
WantedBy=timers.target
EOF
```

### Enable & Verify

```bash
systemctl --user daemon-reload
systemctl --user enable --now dailyaidigest.timer
systemctl --user list-timers
```

### Scheduling Behavior

| Scenario | What Happens |
|---|---|
| PC on at 10:00 | Runs around 10:00–10:05 |
| PC off at 10:00 | Runs within ~5 minutes after next login (`Persistent=true`) |
| Saturday / Sunday | Doesn't run |
| Reboot at 3 PM after missing 10 AM | Runs shortly after login |
| Reboot before 10 AM | Waits until 10:00 |
| Already ran today | Skips (daily lock file prevents duplicates) |

---

## 🧠 Tech Stack

| Component | Technology |
|---|---|
| **Orchestration** | [LangGraph](https://github.com/langchain-ai/langgraph) (StateGraph) |
| **LLM Framework** | [LangChain](https://github.com/langchain-ai/langchain) |
| **Local LLM** | [Ollama](https://ollama.com/) with Llama 3.1 |
| **Web Scraping** | [Playwright](https://playwright.dev/python/) (headless Chromium) |
| **RSS Parsing** | [feedparser](https://github.com/kurtmckee/feedparser) |
| **HTML Parsing** | [Beautiful Soup 4](https://www.crummy.com/software/BeautifulSoup/) |
| **HTTP** | [requests](https://docs.python-requests.org/) |
| **Database** | [SQLAlchemy](https://www.sqlalchemy.org/) + SQLite |
| **Schema Validation** | [Pydantic](https://docs.pydantic.dev/) |
| **Email** | Python `smtplib` + Gmail SMTP (STARTTLS) |
| **Async** | Python `asyncio` |
| **Config** | [python-dotenv](https://github.com/theskumar/python-dotenv) |

---

## 📊 Data Sources Breakdown

### Blog & News RSS Feeds (20 sources)

| Source | Feed |
|---|---|
| OpenAI News | `openai.com/news/rss.xml` |
| Google AI Blog | `blog.google/technology/ai/rss/` |
| Google DeepMind | `deepmind.google/blog/rss.xml` |
| Microsoft Research | `microsoft.com/en-us/research/feed/` |
| NVIDIA Blog | `blogs.nvidia.com/feed/` |
| NVIDIA Developer | `developer.nvidia.com/blog/feed/` |
| Hugging Face Blog | `huggingface.co/blog/feed.xml` |
| Apple ML Research | `machinelearning.apple.com/rss.xml` |
| AWS AI Blog | `aws.amazon.com/blogs/ai/feed/` |
| TechCrunch AI | `techcrunch.com/category/artificial-intelligence/feed/` |
| VentureBeat | `venturebeat.com/feed/` |
| MIT Technology Review | `technologyreview.com/topic/artificial-intelligence/feed` |
| BAIR Blog | `bair.berkeley.edu/blog/feed.xml` |
| LangChain Blog | `blog.langchain.dev/rss/` |
| Modal Blog | `modal.com/blog/rss.xml` |
| Replicate Blog | `replicate.com/blog/rss.xml` |
| Cloudflare Blog | `blog.cloudflare.com/rss/` |
| Docker Blog | `docker.com/blog/feed/` |
| Amazon Science | `amazon.science/latest-news/rss` |
| Papers With Code | `paperswithcode.com/rss.xml` |

### arXiv Research Papers (7 categories)

| Category | Description |
|---|---|
| cs.AI | Artificial Intelligence |
| cs.LG | Machine Learning |
| cs.CL | Computation and Language (NLP) |
| cs.CV | Computer Vision |
| cs.RO | Robotics |
| cs.IR | Information Retrieval |
| stat.ML | Statistical Machine Learning |

### Web Scraping

| Source | Method | Items |
|---|---|---|
| GitHub Trending | Playwright + BeautifulSoup | Top 10 repos |
| Hugging Face Models | Playwright locators | Top 10 models |

---

## 📬 Email Output

The generated email follows a botanical-themed design with:

- 📰 **Top News** section with a featured story (gold border) and impact badges
- 💻 **GitHub Repositories** section with "Open Source" badges
- 🤖 **Hugging Face Models** section with "AI Model" badges
- 📌 **Executive Summary** with top-3 key insights
- Each item includes LLM-generated editorial commentary
- Responsive design that works across email clients

---

## 🗄️ Database Schema

All ranked items are persisted in `data/digest.db` (SQLite) with the following schema:

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER (PK) | Auto-incrementing primary key |
| `source` | VARCHAR(255) | Origin feed identifier |
| `type` | VARCHAR(255) | `blog`, `paper`, `repo`, or `model` |
| `title` | TEXT | Item title |
| `url` | TEXT | Link to the item |
| `summary` | TEXT | Item description/abstract |
| `authors` | TEXT (JSON) | List of author names |
| `tags` | TEXT (JSON) | List of topic tags |
| `published` | VARCHAR(255) | Publication date |
| `language` | VARCHAR(255) | Programming language (repos) |
| `stars` | VARCHAR(255) | GitHub star count |
| `downloads` | VARCHAR(255) | Hugging Face download count |
| `likes` | VARCHAR(255) | Hugging Face like count |
| `heuristic_score` | FLOAT | Score from heuristic ranking stage |
| `llm_score` | FLOAT | Score from LLM ranking stage |
| `ranked_reason` | TEXT | LLM's reasoning for the ranking |
| `metadata_json` | TEXT (JSON) | Additional metadata |

A unique constraint on `(source, url)` prevents duplicate entries.

---

## 🛠️ Customization

### Adding New RSS Sources

Edit `BLOG_RSS_FEEDS` or `ARXIV_RSS_FEEDS` in `digest_agent/utils/fetchers.py`:

```python
BLOG_RSS_FEEDS = [
    # ...existing feeds...
    {"source": "my_new_source", "type": "blog", "url": "https://example.com/feed.xml"},
]
```

### Adjusting Heuristic Weights

Edit `SOURCE_WEIGHTS` and `IMPORTANT_KEYWORDS` in `digest_agent/utils/ranking/heuristic_ranking_tool.py` to tune what the heuristic prioritizes.

### Changing the LLM Model

Edit the model name in `digest_agent/utils/ranking/llm_ranker.py` and `digest_agent/utils/summarizer.py`:

```python
llm = ChatOllama(model="your-model-name")
```

### Modifying Selection Counts

Adjust how many items are selected in `digest_agent/utils/ranking/llm_ranker.py`:

```python
final_news = enforce_limits(..., 10)    # Change 10 for more/fewer news
final_repos = enforce_limits(..., 5)    # Change 5 for more/fewer repos
final_models = enforce_limits(..., 5)   # Change 5 for more/fewer models
```

---

## ⚠️ Troubleshooting

| Issue | Solution |
|---|---|
| `playwright` errors | Run `playwright install chromium` |
| Gmail authentication fails | Ensure 2-Step Verification is on and use an App Password (not your regular password) |
| Ollama connection refused | Make sure `ollama serve` is running |
| Empty GitHub/HuggingFace results | These use headless browsers; ensure Playwright Chromium is installed |
| `ModuleNotFoundError` | Activate your virtual environment: `source .venv/bin/activate` |
| Slow execution | First run pulls LLM model; subsequent runs are faster. RSS feeds run concurrently |

---

## 📄 License

This project is open source. Feel free to use, modify, and distribute.

---

<p align="center">
  Crafted with 🤖 AI &nbsp;•&nbsp; <a href="https://github.com/hamzakpitolwala">GitHub</a>
<<<<<<< HEAD
</p>
=======
</p>
>>>>>>> 1ff49e9 (updated readme)
