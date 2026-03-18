import os
from typing import List, Dict, Any

from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
)
from deepeval import evaluate


# ----------------------------
# Config (IMPORTANT)
# ----------------------------

# Increase timeout (optional but recommended)
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "180"


# ----------------------------
# Evaluation Function
# ----------------------------

def run_evaluation(
    query: str,
    response: str,
    contexts: List[str],
    expected_output: str = None
) -> Dict[str, Any]:

    # ✅ Reduce context size (CRITICAL)
    contexts = contexts[:3]
    contexts = [c[:500] for c in contexts]

    test_case = LLMTestCase(
        input=query,
        actual_output=response,
        retrieval_context=contexts,
        expected_output=expected_output,
    )

    # ✅ Keep metrics minimal (avoid timeout)
    metrics = [
        FaithfulnessMetric(
            threshold=0.7,
        ),
        AnswerRelevancyMetric(
            threshold=0.7,
        ),
    ]

    results = evaluate(
        test_cases=[test_case],
        metrics=metrics,
        async_mode=False,   # ✅ CRITICAL FIX
    )

    # ----------------------------
    # Parse Results Safely
    # ----------------------------

    formatted = {}

    if not results.test_results:
        return formatted

    test_result = results.test_results[0]

    for metric in test_result.metrics_data:
        formatted[metric.name] = {
            "score": metric.score,
            "passed": getattr(metric, "success", None),
            "reason": getattr(metric, "reason", None),
        }

    return formatted