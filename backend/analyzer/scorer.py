from .heuristics import run_heuristics
from .perplexity import compute_perplexity, perplexity_to_ai_score


# Weight distribution: perplexity is the strongest signal
WEIGHTS = {
    "perplexity": 0.45,
    "heuristics": 0.55,
}


def analyze(text: str) -> dict:
    heuristics = run_heuristics(text)
    perplexity = compute_perplexity(text)
    perplexity_score = perplexity_to_ai_score(perplexity)

    final_score = round(
        WEIGHTS["perplexity"] * perplexity_score
        + WEIGHTS["heuristics"] * heuristics["heuristic_ai_score"],
        3,
    )

    if final_score >= 0.7:
        verdict = "Likely AI-generated"
        confidence = "High"
    elif final_score >= 0.45:
        verdict = "Uncertain"
        confidence = "Low"
    else:
        verdict = "Likely Human-written"
        confidence = "High"

    return {
        "ai_probability": final_score,
        "verdict": verdict,
        "confidence": confidence,
        "perplexity": {
            "raw": perplexity,
            "ai_score": perplexity_score,
        },
        "heuristics": heuristics,
    }
