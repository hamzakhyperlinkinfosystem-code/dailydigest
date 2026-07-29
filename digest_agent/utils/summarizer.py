from __future__ import annotations

import json
from typing import List, Dict, Any
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import datetime

load_dotenv()


def build_summary(news: List[Dict[str, Any]], repos: List[Dict[str, Any]], models: List[Dict[str, Any]]) -> str:
    # Force JSON mode for highly reliable structured output
    llm = ChatOllama(model="llama3.1", format="json")

    def _format_items(items: List[Dict[str, Any]], prefix: str) -> str:
        formatted = []
        for idx, i in enumerate(items):
            title = i.get('title', '')
            raw_summary = str(i.get('summary', ''))
            summary = raw_summary[:200] + ("..." if len(raw_summary) > 200 else "")
            formatted.append(f"ID: {prefix}_{idx}\nTitle: {title}\nSummary: {summary}")
        return "\n\n".join(formatted)

    text = "--- TOP HEADLINES ---\n" + _format_items(news, "news") + "\n\n"
    text += "--- GITHUB REPOSITORIES ---\n" + _format_items(repos, "repo") + "\n\n"
    text += "--- HUGGING FACE MODELS ---\n" + _format_items(models, "model")

    prompt = f"""
You are an expert AI Technology Editor. You must analyze the provided items and return ONLY a valid JSON object containing your editorial insights. Do not output any markdown formatting or text outside the JSON block.

JSON SCHEMA REQUIREMENT:
{{
  "subtitle": "A one-line subtitle summarizing today's AI landscape.",
  "executive_summary": [
    "bullet 1 summarizing a major development",
    "bullet 2",
    "bullet 3"
  ],
  "news_insights": {{
    "news_0": {{
      "why_it_matters": "Explain why readers should care (1 sentence).",
      "impact": "High / Medium / Low"
    }}
  }},
  "repo_insights": {{
    "repo_0": "Purpose / What it does (1 concise sentence)."
  }},
  "model_insights": {{
    "model_0": "What makes it interesting (1 concise sentence)."
  }}
}}

INSTRUCTIONS:
1. Provide an insight for EVERY item listed in the data. Use the exact ID provided.
2. Keep all sentences extremely concise.
3. Output valid JSON only.

Here is the data:
{text}
"""

    messages = [
        SystemMessage(content="You output strict JSON. You are an AI editorial assistant."),
        HumanMessage(content=prompt),
    ]

    print("\n\n--- Generating Insights (JSON) ---\n", flush=True)
    resp = llm.invoke(messages)
    
    try:
        content_str = str(getattr(resp, "content", resp))
        insights = json.loads(content_str)
    except Exception as e:
        print(f"Failed to parse LLM JSON: {e}")
        insights = {}

    subtitle = insights.get("subtitle", "The latest advancements in AI")
    exec_summary = insights.get("executive_summary", [])
    news_insights = insights.get("news_insights", {})
    repo_insights = insights.get("repo_insights", {})
    model_insights = insights.get("model_insights", {})

    current_date = datetime.datetime.now().strftime("%B %d, %Y")

    # HTML Templating
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{ font-family: Helvetica, Arial, sans-serif; background-color: #F7F4EC; color: #2E2B26; line-height: 1.7; margin: 0; padding: 20px; letter-spacing: 0.2px; }}
        .container {{ max-width: 900px; margin: 0 auto; background: #F7F4EC; border-radius: 18px; overflow: hidden; }}
        .header {{ text-align: center; padding: 40px 20px 20px; }}
        .header h1 {{ font-family: Georgia, "Baskerville", "Times New Roman", serif; font-size: 42px; color: #2E2B26; margin: 0 0 10px 0; font-weight: normal; }}
        .header p {{ font-size: 16px; color: #6D665E; margin: 0 0 20px 0; font-style: italic; }}
        .header .date {{ font-size: 13px; color: #A8B5A2; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 30px; }}
        .divider-botanical {{ text-align: center; margin: 20px 0; color: #A8B5A2; font-size: 24px; }}
        .content {{ padding: 0 20px 40px; }}
        .section-title {{ font-family: Georgia, "Baskerville", "Times New Roman", serif; font-size: 28px; color: #355E3B; margin: 40px 0 20px 0; padding-bottom: 15px; border-bottom: 1px solid #B08D57; font-weight: normal; }}
        .exec-summary {{ background: #FFFDF8; padding: 30px; border: 1px solid #B08D57; border-radius: 18px; margin-bottom: 40px; box-shadow: 0 6px 20px rgba(46,43,38,0.08); }}
        .exec-summary h2 {{ font-family: Georgia, "Baskerville", "Times New Roman", serif; color: #B08D57; margin-top: 0; font-size: 22px; font-weight: normal; }}
        .exec-summary ul {{ margin: 0; padding-left: 20px; }}
        .exec-summary li {{ margin-bottom: 12px; font-size: 16px; color: #2E2B26; }}
        .card {{ background: #FFFDF8; border: 1px solid #D7CFBF; border-left: 4px solid #A8B5A2; border-radius: 18px; padding: 30px; margin-bottom: 30px; box-shadow: 0 6px 20px rgba(46,43,38,0.08); }}
        .card.featured {{ border: 1px solid #B08D57; border-left: 4px solid #B08D57; }}
        .card h3 {{ font-family: Georgia, "Baskerville", "Times New Roman", serif; font-size: 22px; color: #2E2B26; margin: 15px 0 10px 0; font-weight: normal; }}
        .card a {{ color: #2E2B26; text-decoration: none; }}
        .card a:hover {{ color: #2F5D50; }}
        .badge {{ display: inline-block; padding: 4px 12px; font-size: 13px; border-radius: 999px; margin-bottom: 15px; background: #F7F4EC; color: #6D665E; border: 1px solid #D7CFBF; text-transform: uppercase; letter-spacing: 0.5px; }}
        .badge-featured {{ background: #FFFDF8; color: #B08D57; border-color: #B08D57; font-weight: bold; }}
        .why-matters {{ font-weight: bold; font-size: 16px; color: #355E3B; margin: 15px 0 5px 0; }}
        .summary-text {{ font-size: 16px; color: #6D665E; margin: 0 0 20px 0; }}
        .btn {{ display: inline-block; background-color: #355E3B; color: #ffffff !important; padding: 10px 24px; border-radius: 999px; text-decoration: none; font-size: 14px; font-weight: bold; }}
        .btn:hover {{ background-color: #567C5A; }}
        .footer {{ text-align: center; padding: 40px 20px; font-size: 13px; color: #6D665E; border-top: 1px solid #D7CFBF; margin-top: 40px; }}
        .footer a {{ color: #2F5D50; text-decoration: none; margin: 0 10px; }}
    </style>
    </head>
    <body>
    <div class="container">
        <div class="header">
            <h1>Daily AI Digest</h1>
            <p>"{subtitle}"</p>
            <div class="date">{current_date} &nbsp;•&nbsp; Curated Intelligence</div>
            <div class="divider-botanical">🌿 🍃 🌿</div>
        </div>
        <div class="content">
    """
    
    # Executive Summary
    if exec_summary:
        html += """
        <div class="exec-summary">
            <h2>📌 Top Insights</h2>
            <ul>
        """
        for bullet in exec_summary:
            html += f"<li>{bullet}</li>"
        html += """
            </ul>
        </div>
        """
        
    # Top Headlines
    if news:
        html += '<div class="section-title">📰 Top News</div>'
        for idx, item in enumerate(news):
            insight = news_insights.get(f"news_{idx}", {})
            why = insight.get("why_it_matters", "")
            impact = insight.get("impact", "Medium")
            
            raw_summary = str(item.get("summary", ""))
            truncated_summary = raw_summary[:400] + ("..." if len(raw_summary) > 400 else "")
            
            if idx == 0:
                card_class = "card featured"
                badge = '<span class="badge badge-featured">✨ Featured Story</span>'
            else:
                card_class = "card"
                badge = f'<span class="badge">{impact} Impact</span>'

            html += f"""
            <div class="{card_class}">
                {badge}
                <h3><a href="{item.get('url')}">{item.get('title')}</a></h3>
                <div class="why-matters">Key Insight:</div>
                <p class="summary-text" style="font-style: italic;">{why}</p>
                <p class="summary-text">{truncated_summary}</p>
                <a href="{item.get('url')}" class="btn">Read Article &rarr;</a>
            </div>
            """

    # Repositories
    if repos:
        html += '<div class="section-title">💻 GitHub Repositories</div>'
        for idx, item in enumerate(repos):
            insight = repo_insights.get(f"repo_{idx}", "")
            html += f"""
            <div class="card">
                <span class="badge">Open Source</span>
                <h3><a href="{item.get('url')}">{item.get('title')}</a></h3>
                <p class="summary-text">{insight}</p>
                <a href="{item.get('url')}" class="btn">View Repository &rarr;</a>
            </div>
            """

    # Models
    if models:
        html += '<div class="section-title">🤖 Hugging Face Models</div>'
        for idx, item in enumerate(models):
            insight = model_insights.get(f"model_{idx}", "")
            html += f"""
            <div class="card">
                <span class="badge">AI Model</span>
                <h3><a href="{item.get('url')}">{item.get('title')}</a></h3>
                <p class="summary-text">{insight}</p>
                <a href="{item.get('url')}" class="btn">View Model &rarr;</a>
            </div>
            """
            
    # Footer
    html += """
        </div>
        <div class="divider-botanical">🌿</div>
        <div class="footer">
            <p>Crafted with AI &nbsp;•&nbsp; <a href="https://github.com/hamzakhyperlinkinfosystem-code">GitHub</a> &nbsp;</p>
        </div>
    </div>
    </body>
    </html>
    """

    return html

#add after integrating
#•&nbsp; <a href="#">Website</a> &nbsp;•&nbsp; <a href="#">Feedback</a> &nbsp;•&nbsp; <a href="#">Unsubscribe</a>
