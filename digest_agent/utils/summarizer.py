from __future__ import annotations

import json
from typing import List, Dict, Any
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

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

    # HTML Templating
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ font-family: 'Inter', Arial, sans-serif; background-color: #f4f7f6; color: #333; line-height: 1.6; margin: 0; padding: 20px; }}
        .container {{ max-width: 650px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }}
        .header {{ background-color: #1a1a1a; color: #fff; padding: 30px 20px; text-align: center; border-bottom: 4px solid #4f46e5; }}
        .header h1 {{ margin: 0; font-size: 28px; font-weight: 800; letter-spacing: -0.5px; }}
        .header p {{ margin: 10px 0 0 0; font-size: 14px; color: #a1a1aa; }}
        .content {{ padding: 30px; }}
        .section-title {{ font-size: 20px; font-weight: 700; color: #111827; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 2px solid #e5e7eb; }}
        .exec-summary {{ background: #fef3c7; padding: 20px; border-left: 4px solid #f59e0b; border-radius: 8px; margin-bottom: 30px; }}
        .exec-summary ul {{ margin: 0; padding-left: 20px; }}
        .exec-summary li {{ margin-bottom: 8px; font-size: 15px; color: #92400e; }}
        
        .card {{ background: #ffffff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 20px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        .card h3 {{ margin: 0 0 10px 0; font-size: 18px; color: #111827; }}
        .card a {{ color: #4f46e5; text-decoration: none; }}
        .card a:hover {{ text-decoration: underline; }}
        .badge {{ display: inline-block; padding: 4px 8px; font-size: 12px; font-weight: 600; border-radius: 999px; margin-bottom: 10px; }}
        .badge-high {{ background: #fee2e2; color: #991b1b; }}
        .badge-medium {{ background: #fef3c7; color: #92400e; }}
        .badge-low {{ background: #d1fae5; color: #065f46; }}
        .why-matters {{ font-weight: 600; font-size: 14px; color: #374151; margin: 10px 0 5px 0; }}
        .summary-text {{ font-size: 14px; color: #4b5563; margin: 0; }}
        
        .repo-table {{ width: 100%; border-collapse: collapse; margin-bottom: 30px; }}
        .repo-table th, .repo-table td {{ text-align: left; padding: 12px; border-bottom: 1px solid #e5e7eb; font-size: 14px; }}
        .repo-table th {{ background: #f9fafb; font-weight: 600; color: #374151; }}
        .repo-name {{ font-weight: 600; color: #4f46e5; text-decoration: none; }}
        
        .footer {{ text-align: center; padding: 30px; background: #f9fafb; font-size: 12px; color: #6b7280; border-top: 1px solid #e5e7eb; }}
    </style>
    </head>
    <body>
    <div class="container">
        <div class="header">
            <h1>📰 Daily AI Digest</h1>
            <p>{subtitle}</p>
        </div>
        <div class="content">
    """
    
    # Executive Summary
    if exec_summary:
        html += """
        <div class="section-title">📌 Executive Summary</div>
        <div class="exec-summary">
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
        html += '<div class="section-title">🔥 Top Headlines</div>'
        for idx, item in enumerate(news):
            insight = news_insights.get(f"news_{idx}", {})
            why = insight.get("why_it_matters", "")
            impact = insight.get("impact", "Medium")
            
            badge_class = "badge-medium"
            if "High" in impact: badge_class = "badge-high"
            if "Low" in impact: badge_class = "badge-low"
            
            raw_summary = str(item.get("summary", ""))
            truncated_summary = raw_summary[:400] + ("..." if len(raw_summary) > 400 else "")
            
            html += f"""
            <div class="card">
                <span class="badge {badge_class}">{impact} Impact</span>
                <h3><a href="{item.get('url')}">{item.get('title')}</a></h3>
                <div class="why-matters">Why it matters:</div>
                <p class="summary-text" style="margin-bottom: 10px;"><i>{why}</i></p>
                <p class="summary-text">{truncated_summary}</p>
            </div>
            """

    # Repositories
    if repos:
        html += '<div class="section-title">💻 Trending GitHub Repositories</div>'
        for idx, item in enumerate(repos):
            insight = repo_insights.get(f"repo_{idx}", "")
            html += f"""
            <div class="card">
                <h3><a href="{item.get('url')}">{item.get('title')}</a></h3>
                <p class="summary-text">{insight}</p>
            </div>
            """

    # Models
    if models:
        html += '<div class="section-title">🤗 Trending Hugging Face Models</div>'
        html += """
        <table class="repo-table">
            <thead>
                <tr>
                    <th>Model Name</th>
                    <th>Why it's interesting</th>
                </tr>
            </thead>
            <tbody>
        """
        for idx, item in enumerate(models):
            insight = model_insights.get(f"model_{idx}", "")
            html += f"""
                <tr>
                    <td><a href="{item.get('url')}" class="repo-name">{item.get('title')}</a></td>
                    <td>{insight}</td>
                </tr>
            """
        html += """
            </tbody>
        </table>
        """
        
    # Footer
    html += """
        </div>
        <div class="footer">
            Generated automatically by Daily AI Digest<br>
            Stay ahead of the curve.
        </div>
    </div>
    </body>
    </html>
    """

    return html
