# AI News Digest

## Setup
1. Create a virtual environment.
2. Install dependencies:
   pip install -r requirements.txt
3. Copy `.env.example` to `.env` and fill in values.
4. Make sure your Gmail account has 2-Step Verification and an App Password.
5. Run:
   python run_daily.py

## Notes
- This first version uses a cloud LLM for summaries.
- Gmail SMTP uses port 587 with STARTTLS.
- You can schedule this script with cron or Task Scheduler.