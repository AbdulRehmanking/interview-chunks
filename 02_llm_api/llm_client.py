"""
CHUNK 02 — LLM API Connection
==============================
Covers:
- OpenAI API connection
- Anthropic Claude API connection
- Streaming responses
- Chat history / memory
- Error handling
- Cost tracking
"""

import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

# ── Anthropic Claude ──────────────────────────────────────────
class ClaudeClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model  = "claude-sonnet-4-6"
        self.history = []

    def chat(self, user_message: str) -> str:
        """Single message chat"""
        self.history.append({"role": "user", "content": user_message})

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system="You are a helpful assistant.",
            messages=self.history
        )

        assistant_message = response.content[0].text
        self.history.append({"role": "assistant", "content": assistant_message})

        # Track usage
        print(f"[Tokens] Input: {response.usage.input_tokens} | "
              f"Output: {response.usage.output_tokens}")
        return assistant_message

    def stream_chat(self, user_message: str):
        """Stream response token by token"""
        with self.client.messages.stream(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": user_message}]
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
        print()  # newline after stream

    def reset_history(self):
        self.history = []
        print("History cleared.")


# ── OpenAI (same pattern) ─────────────────────────────────────
class OpenAIClient:
    def __init__(self):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model  = "gpt-4o-mini"
            self.history = [{"role": "system", "content": "You are a helpful assistant."}]
        except ImportError:
            print("openai not installed. Run: pip install openai")

    def chat(self, user_message: str) -> str:
        self.history.append({"role": "user", "content": user_message})
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.history
        )
        reply = response.choices[0].message.content
        self.history.append({"role": "assistant", "content": reply})
        print(f"[Tokens] {response.usage.total_tokens} total")
        return reply


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Claude Chat Demo ===")
    claude = ClaudeClient()

    # Multi-turn conversation
    print(claude.chat("What is JWT authentication?"))
    print(claude.chat("Give me a Python code example for it."))

    print("\n=== Streaming Demo ===")
    claude.stream_chat("Explain RAG in 3 sentences.")
