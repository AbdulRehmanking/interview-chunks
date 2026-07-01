"""
CHUNK 05 — Automation Workflows
=================================
Covers:
- Lead generation automation
- Email notification system
- Data pipeline automation
- Webhook handler (n8n / Make.com style)
- Scheduled job runner
- Opportunity detection system
"""

import os
import json
import time
import requests
import schedule
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


# ── 1. Lead Generation Agent ─────────────────────────────────
class LeadGenerationAgent:
    def __init__(self):
        self.leads = []

    def scrape_leads(self, source: str) -> list[dict]:
        """Simulate lead scraping from a source"""
        print(f"🔍 Scraping leads from: {source}")
        # In production: use requests + BeautifulSoup or an API
        mock_leads = [
            {"name": "Alice Johnson", "email": "alice@company.com",
             "company": "TechCorp", "source": source},
            {"name": "Bob Smith",    "email": "bob@startup.io",
             "company": "StartupIO", "source": source},
        ]
        self.leads.extend(mock_leads)
        return mock_leads

    def enrich_lead(self, lead: dict) -> dict:
        """Add extra data to a lead (company size, industry, etc.)"""
        # In production: call Clearbit, Apollo, or Hunter.io API
        lead["enriched"]      = True
        lead["company_size"]  = "50-200"
        lead["industry"]      = "Technology"
        lead["score"]         = self._score_lead(lead)
        return lead

    def _score_lead(self, lead: dict) -> int:
        """Score lead quality 0-100"""
        score = 50
        if "tech" in lead.get("company", "").lower(): score += 20
        if lead.get("company_size") == "50-200":       score += 15
        return min(score, 100)

    def filter_qualified(self, min_score: int = 60) -> list[dict]:
        return [l for l in self.leads if l.get("score", 0) >= min_score]

    def run(self, sources: list[str]) -> list[dict]:
        for source in sources:
            raw_leads = self.scrape_leads(source)
            for lead in raw_leads:
                self.enrich_lead(lead)
        qualified = self.filter_qualified()
        print(f"✅ Found {len(qualified)} qualified leads out of {len(self.leads)}")
        return qualified


# ── 2. Opportunity Detection System ──────────────────────────
class OpportunityDetector:
    """Monitors job boards for relevant freelance opportunities"""

    def __init__(self, keywords: list[str]):
        self.keywords    = [k.lower() for k in keywords]
        self.webhook_url = os.getenv("NOTIFICATION_WEBHOOK_URL", "")

    def check_opportunity(self, posting: dict) -> bool:
        """Check if a posting matches our expertise"""
        text = f"{posting.get('title','')} {posting.get('description','')}".lower()
        return any(kw in text for kw in self.keywords)

    def send_notification(self, opportunity: dict) -> None:
        """Send real-time notification via webhook"""
        message = {
            "text": f"🚀 New Opportunity: {opportunity['title']}",
            "details": opportunity
        }
        if self.webhook_url:
            try:
                requests.post(self.webhook_url, json=message, timeout=5)
                print(f"📬 Notification sent for: {opportunity['title']}")
            except Exception as e:
                print(f"⚠️ Notification failed: {e}")
        else:
            print(f"📢 [LOCAL] New opportunity: {opportunity['title']}")

    def scan_postings(self, postings: list[dict]) -> list[dict]:
        matched = []
        for posting in postings:
            if self.check_opportunity(posting):
                matched.append(posting)
                self.send_notification(posting)
        return matched


# ── 3. Webhook Handler (n8n / Make.com style) ────────────────
from flask import Flask, request, jsonify

webhook_app = Flask(__name__)

@webhook_app.route("/webhook/lead", methods=["POST"])
def handle_lead_webhook():
    """Receive lead data from Make.com or n8n"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data"}), 400

    # Process the lead
    agent  = LeadGenerationAgent()
    lead   = agent.enrich_lead(data)
    action = "qualified" if lead["score"] >= 60 else "disqualified"

    return jsonify({
        "status":  "processed",
        "action":  action,
        "score":   lead["score"],
        "lead":    lead
    }), 200


@webhook_app.route("/webhook/notification", methods=["POST"])
def handle_notification():
    """Receive notifications from automation tools"""
    data = request.get_json()
    print(f"📨 Webhook received: {json.dumps(data, indent=2)}")
    return jsonify({"status": "received"}), 200


# ── 4. Scheduled Automation ───────────────────────────────────
def run_daily_lead_scan():
    print(f"\n⏰ Running daily scan at {datetime.now().strftime('%H:%M:%S')}")
    agent    = LeadGenerationAgent()
    detector = OpportunityDetector(
        keywords=["python", "llm", "ai", "machine learning", "flutter", "api"]
    )
    # Scan for leads
    agent.run(sources=["linkedin", "upwork", "fiverr"])
    # Scan for opportunities
    mock_postings = [
        {"title": "Python LLM Developer", "description": "Build AI chatbots using LLM APIs"},
        {"title": "Flutter Developer",     "description": "Mobile app for e-commerce"},
        {"title": "React Frontend",        "description": "UI components for dashboard"},
    ]
    matched = detector.scan_postings(mock_postings)
    print(f"✅ Scan complete. {len(matched)} opportunities found.")


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== LEAD GENERATION ===")
    agent  = LeadGenerationAgent()
    leads  = agent.run(["linkedin.com", "github.com"])
    for l in leads:
        print(f"  → {l['name']} | Score: {l['score']}")

    print("\n=== OPPORTUNITY DETECTION ===")
    detector = OpportunityDetector(["python", "llm", "ai", "flutter"])
    postings = [
        {"title": "AI/ML Engineer",     "description": "LLM integration with Python"},
        {"title": "WordPress Designer", "description": "Build a blog theme"},
        {"title": "LLM Chatbot Dev",    "description": "Build AI chatbot with API"},
    ]
    matched = detector.scan_postings(postings)
    print(f"Matched {len(matched)} relevant opportunities")

    # Uncomment to run webhook server
    # webhook_app.run(port=5001, debug=True)

    # Uncomment to run scheduled automation
    # schedule.every().day.at("09:00").do(run_daily_lead_scan)
    # while True:
    #     schedule.run_pending()
    #     time.sleep(60)
