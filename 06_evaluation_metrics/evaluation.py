"""
CHUNK 06 — Evaluation: Accuracy, Performance & Cost
=====================================================
Covers:
- ML model evaluation (accuracy, precision, recall, F1)
- Confusion matrix
- API performance benchmarking
- LLM cost tracking and estimation
- Latency measurement
- A/B testing framework
"""

import time
import json
import statistics
from datetime import datetime
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report,
    roc_auc_score
)
import numpy as np


# ── 1. ML Model Evaluator ─────────────────────────────────────
class ModelEvaluator:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.results    = {}

    def evaluate(self, y_true, y_pred, y_prob=None) -> dict:
        """Full evaluation suite"""
        self.results = {
            "model":     self.model_name,
            "timestamp": datetime.now().isoformat(),
            "accuracy":  round(accuracy_score(y_true, y_pred), 4),
            "precision": round(precision_score(y_true, y_pred, average="weighted",
                                               zero_division=0), 4),
            "recall":    round(recall_score(y_true, y_pred, average="weighted",
                                            zero_division=0), 4),
            "f1_score":  round(f1_score(y_true, y_pred, average="weighted",
                                        zero_division=0), 4),
            "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        }
        if y_prob is not None and len(np.unique(y_true)) == 2:
            self.results["roc_auc"] = round(roc_auc_score(y_true, y_prob), 4)

        return self.results

    def print_report(self, y_true, y_pred):
        """Human-readable classification report"""
        print(f"\n{'='*50}")
        print(f"Model: {self.model_name}")
        print('='*50)
        print(classification_report(y_true, y_pred))
        print(f"Confusion Matrix:\n{confusion_matrix(y_true, y_pred)}")

    def compare_models(self, results_list: list[dict]) -> dict:
        """Find best model from list of results"""
        best = max(results_list, key=lambda x: x["f1_score"])
        print(f"\n🏆 Best Model: {best['model']} (F1: {best['f1_score']})")
        return best


# ── 2. Performance Benchmarker ────────────────────────────────
class PerformanceBenchmark:
    def __init__(self):
        self.timings = []

    def measure(self, func, *args, runs: int = 5, **kwargs):
        """Measure function execution time over multiple runs"""
        times = []
        for _ in range(runs):
            start  = time.perf_counter()
            result = func(*args, **kwargs)
            end    = time.perf_counter()
            times.append((end - start) * 1000)  # ms

        self.timings = times
        stats = {
            "function":  func.__name__,
            "runs":      runs,
            "mean_ms":   round(statistics.mean(times), 2),
            "min_ms":    round(min(times), 2),
            "max_ms":    round(max(times), 2),
            "stdev_ms":  round(statistics.stdev(times), 2) if runs > 1 else 0,
        }
        print(f"⚡ {func.__name__}: avg {stats['mean_ms']}ms "
              f"(min: {stats['min_ms']}ms, max: {stats['max_ms']}ms)")
        return stats, result


# ── 3. LLM Cost Tracker ───────────────────────────────────────
class LLMCostTracker:
    # Pricing per 1M tokens (as of 2025)
    PRICING = {
        "claude-sonnet-4-6": {"input": 3.00,  "output": 15.00},
        "claude-haiku-4-5":  {"input": 0.25,  "output": 1.25},
        "gpt-4o":            {"input": 5.00,  "output": 15.00},
        "gpt-4o-mini":       {"input": 0.15,  "output": 0.60},
    }

    def __init__(self):
        self.calls    = []
        self.total_cost = 0.0

    def track(self, model: str, input_tokens: int, output_tokens: int,
              task: str = "") -> dict:
        """Track cost of a single LLM call"""
        pricing = self.PRICING.get(model, {"input": 1.0, "output": 3.0})

        input_cost  = (input_tokens  / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        total_cost  = input_cost + output_cost

        record = {
            "model":         model,
            "task":          task,
            "input_tokens":  input_tokens,
            "output_tokens": output_tokens,
            "cost_usd":      round(total_cost, 6),
            "timestamp":     datetime.now().isoformat(),
        }
        self.calls.append(record)
        self.total_cost += total_cost
        return record

    def summary(self) -> dict:
        return {
            "total_calls":   len(self.calls),
            "total_tokens":  sum(c["input_tokens"] + c["output_tokens"]
                                 for c in self.calls),
            "total_cost_usd": round(self.total_cost, 6),
            "avg_cost_per_call": round(self.total_cost / len(self.calls), 6)
                                  if self.calls else 0,
        }

    def cheapest_model(self, task_type: str = "chat") -> str:
        costs = {m: p["input"] + p["output"] for m, p in self.PRICING.items()}
        return min(costs, key=costs.get)


# ── 4. A/B Testing Framework ──────────────────────────────────
class ABTest:
    def __init__(self, name: str):
        self.name    = name
        self.results = {"A": [], "B": []}

    def record(self, variant: str, score: float):
        self.results[variant].append(score)

    def analyze(self) -> dict:
        a_scores = self.results["A"]
        b_scores = self.results["B"]
        if not a_scores or not b_scores:
            return {"error": "Need results for both variants"}
        a_mean = statistics.mean(a_scores)
        b_mean = statistics.mean(b_scores)
        winner = "A" if a_mean > b_mean else "B"
        improvement = abs(b_mean - a_mean) / a_mean * 100 if a_mean else 0
        return {
            "test":        self.name,
            "A_mean":      round(a_mean, 4),
            "B_mean":      round(b_mean, 4),
            "winner":      winner,
            "improvement": f"{improvement:.1f}%",
        }


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    # ML Evaluation
    print("=== ML MODEL EVALUATION ===")
    y_true = np.array([0, 1, 1, 0, 1, 0, 1, 1, 0, 0])
    y_pred = np.array([0, 1, 0, 0, 1, 1, 1, 1, 0, 0])
    y_prob = np.array([0.1, 0.9, 0.4, 0.2, 0.8, 0.6, 0.7, 0.95, 0.3, 0.15])

    evaluator = ModelEvaluator("RandomForest_v1")
    results   = evaluator.evaluate(y_true, y_pred, y_prob)
    print(json.dumps(results, indent=2))
    evaluator.print_report(y_true, y_pred)

    # Cost Tracking
    print("\n=== LLM COST TRACKING ===")
    tracker = LLMCostTracker()
    tracker.track("claude-sonnet-4-6", 500, 200, "summarization")
    tracker.track("claude-sonnet-4-6", 1200, 800, "rag_query")
    tracker.track("claude-haiku-4-5",  300,  150, "classification")
    print(json.dumps(tracker.summary(), indent=2))
    print(f"💡 Cheapest model: {tracker.cheapest_model()}")

    # Performance Benchmark
    print("\n=== PERFORMANCE BENCHMARK ===")
    bench = PerformanceBenchmark()
    def dummy_task():
        return sum(range(100000))
    bench.measure(dummy_task, runs=5)

    # A/B Test
    print("\n=== A/B TEST ===")
    ab = ABTest("Prompt Strategy Test")
    for s in [0.72, 0.68, 0.75, 0.70]: ab.record("A", s)
    for s in [0.81, 0.79, 0.83, 0.77]: ab.record("B", s)
    print(json.dumps(ab.analyze(), indent=2))
