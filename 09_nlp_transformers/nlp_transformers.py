"""
CHUNK 09 — NLP + Transformer Models
======================================
Covers:
- Text preprocessing pipeline
- Sentiment analysis (HuggingFace)
- Named Entity Recognition (NER)
- Text classification
- Sentence embeddings (semantic similarity)
- Tokenization
- Zero-shot classification
"""

import os
import re
import string
from dotenv import load_dotenv

load_dotenv()

# ── 1. Text Preprocessing ─────────────────────────────────────
class TextPreprocessor:
    def __init__(self):
        try:
            import nltk
            nltk.download("stopwords", quiet=True)
            nltk.download("punkt", quiet=True)
            nltk.download("wordnet", quiet=True)
            from nltk.corpus import stopwords
            from nltk.stem import WordNetLemmatizer
            self.stop_words  = set(stopwords.words("english"))
            self.lemmatizer  = WordNetLemmatizer()
            self.nltk_ready  = True
        except ImportError:
            self.stop_words  = {"the", "a", "an", "is", "it", "in", "on", "at"}
            self.nltk_ready  = False

    def clean(self, text: str) -> str:
        """Full preprocessing pipeline"""
        text = text.lower()
        text = re.sub(r"http\S+", "", text)           # remove URLs
        text = re.sub(r"@\w+", "", text)               # remove mentions
        text = re.sub(r"#\w+", "", text)               # remove hashtags
        text = re.sub(r"[^\w\s]", "", text)            # remove punctuation
        text = re.sub(r"\d+", "", text)                # remove numbers
        text = re.sub(r"\s+", " ", text).strip()       # normalize whitespace
        return text

    def remove_stopwords(self, text: str) -> str:
        return " ".join(w for w in text.split() if w not in self.stop_words)

    def lemmatize(self, text: str) -> str:
        if not self.nltk_ready:
            return text
        return " ".join(self.lemmatizer.lemmatize(w) for w in text.split())

    def preprocess(self, text: str) -> str:
        """Full pipeline"""
        text = self.clean(text)
        text = self.remove_stopwords(text)
        text = self.lemmatize(text)
        return text


# ── 2. HuggingFace Pipelines ──────────────────────────────────
try:
    from transformers import pipeline
    import torch

    # Sentiment Analysis
    def sentiment_analysis(texts: list[str]) -> list[dict]:
        analyzer = pipeline("sentiment-analysis",
                             model="distilbert-base-uncased-finetuned-sst-2-english")
        results  = analyzer(texts)
        return results

    # Named Entity Recognition
    def named_entity_recognition(text: str) -> list[dict]:
        ner = pipeline("ner",
                        model="dbmdz/bert-large-cased-finetuned-conll03-english",
                        aggregation_strategy="simple")
        entities = ner(text)
        return [{"entity": e["entity_group"], "word": e["word"],
                 "score": round(e["score"], 3)} for e in entities]

    # Zero-Shot Classification
    def zero_shot_classify(text: str, labels: list[str]) -> dict:
        classifier = pipeline("zero-shot-classification",
                               model="facebook/bart-large-mnli")
        result = classifier(text, candidate_labels=labels)
        return dict(zip(result["labels"], [round(s, 3) for s in result["scores"]]))

    # Text Summarization
    def summarize_text(text: str, max_length: int = 100) -> str:
        summarizer = pipeline("summarization",
                               model="facebook/bart-large-cnn")
        result = summarizer(text, max_length=max_length, min_length=30,
                            do_sample=False)
        return result[0]["summary_text"]

    HF_AVAILABLE = True
except ImportError:
    print("transformers not installed. Run: pip install transformers torch")
    HF_AVAILABLE = False


# ── 3. Sentence Embeddings (Semantic Similarity) ─────────────
try:
    from sentence_transformers import SentenceTransformer, util

    def compute_similarity(sentence1: str, sentence2: str) -> float:
        model      = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode([sentence1, sentence2])
        similarity = util.cos_sim(embeddings[0], embeddings[1])
        return round(float(similarity), 4)

    def find_most_similar(query: str, candidates: list[str]) -> tuple[str, float]:
        model      = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode([query] + candidates)
        scores     = util.cos_sim(embeddings[0], embeddings[1:])
        best_idx   = scores.argmax().item()
        return candidates[best_idx], round(float(scores[0][best_idx]), 4)

    SBERT_AVAILABLE = True
except ImportError:
    print("sentence-transformers not installed. Run: pip install sentence-transformers")
    SBERT_AVAILABLE = False


# ── 4. Manual TF-IDF (no dependencies) ───────────────────────
import math
from collections import Counter

class TFIDF:
    def __init__(self):
        self.vocab    = {}
        self.idf      = {}
        self.documents = []

    def fit(self, documents: list[str]):
        self.documents = documents
        n = len(documents)
        # Count document frequency
        df = Counter()
        for doc in documents:
            words = set(doc.lower().split())
            df.update(words)
        # Compute IDF
        self.idf = {word: math.log(n / (count + 1))
                    for word, count in df.items()}

    def transform(self, document: str) -> dict:
        words = document.lower().split()
        tf    = Counter(words)
        total = len(words)
        return {word: (count / total) * self.idf.get(word, 0)
                for word, count in tf.items()}

    def most_important_words(self, document: str, top_k: int = 5) -> list[tuple]:
        scores = self.transform(document)
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== TEXT PREPROCESSING ===")
    preprocessor = TextPreprocessor()
    raw_text = "Check out https://example.com! @user loved the #AI product in 2024!!!"
    print(f"Raw:         {raw_text}")
    print(f"Processed:   {preprocessor.preprocess(raw_text)}")

    print("\n=== TF-IDF ===")
    docs = [
        "machine learning is great for predictions",
        "deep learning uses neural networks",
        "python is great for machine learning and AI",
    ]
    tfidf = TFIDF()
    tfidf.fit(docs)
    print("Top words in doc 3:", tfidf.most_important_words(docs[2]))

    if HF_AVAILABLE:
        print("\n=== SENTIMENT ANALYSIS ===")
        texts   = ["I love this product!", "This is terrible.", "It's okay I guess."]
        results = sentiment_analysis(texts)
        for text, result in zip(texts, results):
            print(f"  '{text}' → {result['label']} ({result['score']:.2f})")

        print("\n=== NER ===")
        ner_result = named_entity_recognition(
            "Apple CEO Tim Cook met with Elon Musk in New York last Monday."
        )
        for entity in ner_result:
            print(f"  {entity['word']:20} → {entity['entity']} ({entity['score']})")

    if SBERT_AVAILABLE:
        print("\n=== SEMANTIC SIMILARITY ===")
        sim = compute_similarity(
            "How do I authenticate an API?",
            "What is the best way to secure API endpoints?"
        )
        print(f"  Similarity: {sim}")

        query      = "I need to fix a bug in my Python code"
        candidates = [
            "Python debugging techniques",
            "Machine learning tutorial",
            "How to cook pasta",
            "Code error troubleshooting guide"
        ]
        best, score = find_most_similar(query, candidates)
        print(f"  Best match: '{best}' (score: {score})")
