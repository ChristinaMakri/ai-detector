import re
import math
import spacy
from collections import Counter

nlp = spacy.load("en_core_web_sm")

AI_CLICHES = [
    "it's important to note", "it is important to note",
    "it's worth noting", "it is worth noting",
    "in conclusion", "to summarize", "in summary",
    "furthermore", "moreover", "additionally",
    "it goes without saying", "needless to say",
    "delve into", "dive into", "shed light on",
    "in the realm of", "in today's world", "in today's society",
    "as an ai", "as a language model",
    "i cannot provide", "i'm unable to",
    "it is crucial to", "it is essential to",
    "plays a crucial role", "plays an important role",
    "a comprehensive", "a holistic approach",
    "leverage", "utilize", "facilitate",
    "in order to", "due to the fact that",
    "at the end of the day", "when it comes to",
]


def compute_burstiness(text: str) -> float:
    """
    Burstiness measures variability in sentence length.
    LLMs produce very uniform sentence lengths → low burstiness.
    High burstiness = more human-like.
    Returns a score 0-1 where 1 = very bursty (human).
    """
    doc = nlp(text)
    lengths = [len(sent) for sent in doc.sents]
    if len(lengths) < 2:
        return 0.5
    mean = sum(lengths) / len(lengths)
    if mean == 0:
        return 0.5
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    std = math.sqrt(variance)
    # Coefficient of variation, clamped to 0-1
    cv = std / mean
    return min(cv, 1.0)


def compute_lexical_diversity(text: str) -> float:
    """
    Type-Token Ratio: unique words / total words.
    LLMs tend to be slightly more repetitive.
    Returns 0-1 where 1 = high diversity (human).
    """
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower())
    if not words:
        return 0.5
    return len(set(words)) / len(words)


def compute_cliche_density(text: str) -> float:
    """
    Fraction of AI clichés found per 100 words.
    Returns 0-1 where 1 = very high cliché usage (AI).
    """
    text_lower = text.lower()
    words = re.findall(r"\b[a-zA-Z]+\b", text_lower)
    if not words:
        return 0.0
    hits = sum(1 for c in AI_CLICHES if c in text_lower)
    # Normalize: >5 clichés per text = almost certainly AI
    return min(hits / 5.0, 1.0)


def compute_structural_uniformity(text: str) -> float:
    """
    Checks if paragraphs have suspiciously similar lengths.
    LLMs tend to produce perfectly balanced paragraphs.
    Returns 0-1 where 1 = very uniform (AI).
    """
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    if len(paragraphs) < 2:
        return 0.5
    lengths = [len(p) for p in paragraphs]
    mean = sum(lengths) / len(lengths)
    if mean == 0:
        return 0.5
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    std = math.sqrt(variance)
    cv = std / mean
    # Low CV = uniform = AI-like
    uniformity = 1.0 - min(cv, 1.0)
    return uniformity


def compute_punctuation_diversity(text: str) -> float:
    """
    Humans use more varied punctuation (dashes, ellipses, semicolons).
    Returns 0-1 where 1 = high diversity (human).
    """
    rich_punctuation = set("—–;:…!?")
    found = set(c for c in text if c in rich_punctuation)
    return min(len(found) / len(rich_punctuation), 1.0)


def run_heuristics(text: str) -> dict:
    burstiness = compute_burstiness(text)
    lexical_diversity = compute_lexical_diversity(text)
    cliche_density = compute_cliche_density(text)
    structural_uniformity = compute_structural_uniformity(text)
    punctuation_diversity = compute_punctuation_diversity(text)

    # Signals that point toward AI (higher = more AI-like)
    ai_signals = {
        "low_burstiness": 1.0 - burstiness,
        "low_lexical_diversity": 1.0 - lexical_diversity,
        "cliche_density": cliche_density,
        "structural_uniformity": structural_uniformity,
        "low_punctuation_diversity": 1.0 - punctuation_diversity,
    }

    return {
        "raw": {
            "burstiness": round(burstiness, 3),
            "lexical_diversity": round(lexical_diversity, 3),
            "cliche_density": round(cliche_density, 3),
            "structural_uniformity": round(structural_uniformity, 3),
            "punctuation_diversity": round(punctuation_diversity, 3),
        },
        "ai_signals": {k: round(v, 3) for k, v in ai_signals.items()},
        "heuristic_ai_score": round(sum(ai_signals.values()) / len(ai_signals), 3),
    }
