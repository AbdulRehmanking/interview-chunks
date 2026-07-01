"""
CHUNK 04 — Generative AI
==========================
Covers:
- Text generation with system prompts
- Structured JSON output
- Summarization
- Code generation
- Translation
- Sentiment analysis
- Few-shot prompting
"""

import os
import json
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL  = "claude-sonnet-4-6"


def call_claude(prompt: str, system: str = "You are a helpful assistant.",
                max_tokens: int = 1024) -> str:
    """Base function to call Claude"""
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text


# ── 1. Text Summarization ─────────────────────────────────────
def summarize(text: str, style: str = "bullet points") -> str:
    return call_claude(
        f"Summarize the following text in {style}:\n\n{text}",
        system="You are an expert summarizer. Be concise and clear."
    )


# ── 2. Structured JSON Output ─────────────────────────────────
def extract_structured_data(text: str) -> dict:
    """Extract structured data and return as JSON"""
    response = call_claude(
        f"""Extract information from this text and return ONLY valid JSON:
        
Text: {text}

Return format:
{{
  "name": "",
  "email": "",
  "skills": [],
  "experience_years": 0
}}""",
        system="You are a data extraction expert. Return only valid JSON, no other text."
    )
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {"error": "Could not parse JSON", "raw": response}


# ── 3. Code Generation ────────────────────────────────────────
def generate_code(task: str, language: str = "Python") -> str:
    return call_claude(
        f"Write a {language} function to: {task}\nInclude comments and error handling.",
        system=f"You are an expert {language} developer. Write clean, production-ready code."
    )


# ── 4. Sentiment Analysis ─────────────────────────────────────
def analyze_sentiment(text: str) -> dict:
    response = call_claude(
        f"""Analyze the sentiment of this text and return ONLY JSON:
Text: "{text}"

Return: {{"sentiment": "positive/negative/neutral", "confidence": 0.0-1.0, "reason": ""}}""",
        system="Return only valid JSON."
    )
    try:
        return json.loads(response)
    except:
        return {"sentiment": "unknown", "raw": response}


# ── 5. Translation ────────────────────────────────────────────
def translate(text: str, target_language: str) -> str:
    return call_claude(
        f"Translate this to {target_language}. Return only the translation:\n\n{text}",
        system=f"You are a professional translator. Translate accurately to {target_language}."
    )


# ── 6. Few-Shot Prompting ─────────────────────────────────────
def classify_with_few_shot(text: str) -> str:
    """Classify text using few-shot examples"""
    return call_claude(
        f"""Classify the following text as SPAM or HAM (not spam).

Examples:
Text: "Win a free iPhone! Click here now!" → SPAM
Text: "Meeting at 3pm tomorrow" → HAM
Text: "You have been selected for a prize!" → SPAM
Text: "Can you review my pull request?" → HAM

Text: "{text}" →""",
        system="You are a spam classifier. Reply with only SPAM or HAM."
    )


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    sample_text = """
    John Smith is a senior developer with 8 years of experience.
    His email is john@example.com and he specializes in Python, ML, and APIs.
    """

    print("=== SUMMARIZATION ===")
    print(summarize("Artificial Intelligence is transforming industries by automating "
                    "complex tasks, improving decision-making, and enabling new products."))

    print("\n=== STRUCTURED EXTRACTION ===")
    data = extract_structured_data(sample_text)
    print(json.dumps(data, indent=2))

    print("\n=== CODE GENERATION ===")
    print(generate_code("sort a list of dictionaries by a given key"))

    print("\n=== SENTIMENT ANALYSIS ===")
    print(analyze_sentiment("I absolutely love this product, it works perfectly!"))

    print("\n=== TRANSLATION ===")
    print(translate("Hello, how are you?", "French"))

    print("\n=== FEW-SHOT CLASSIFICATION ===")
    print(classify_with_few_shot("Congratulations! You won $1000!"))
    print(classify_with_few_shot("Let's sync up for the sprint review"))
