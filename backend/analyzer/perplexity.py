import torch
import math
from transformers import GPT2LMHeadModel, GPT2TokenizerFast

_model = None
_tokenizer = None


def _load_model():
    global _model, _tokenizer
    if _model is None:
        _tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
        _model = GPT2LMHeadModel.from_pretrained("gpt2")
        _model.eval()


def compute_perplexity(text: str) -> float:
    """
    Perplexity measures how 'surprising' the text is to GPT-2.
    LLM-generated text tends to have LOW perplexity (very predictable).
    Human text tends to have HIGHER perplexity.
    """
    _load_model()

    encodings = _tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    input_ids = encodings.input_ids

    if input_ids.shape[1] < 2:
        return 0.0

    with torch.no_grad():
        outputs = _model(input_ids, labels=input_ids)
        loss = outputs.loss

    perplexity = math.exp(loss.item())
    return round(perplexity, 2)


def perplexity_to_ai_score(perplexity: float) -> float:
    """
    Converts raw perplexity to a 0-1 AI probability score.
    Thresholds derived empirically:
      < 20  → very likely AI
      20-60 → uncertain
      > 60  → likely human
    """
    if perplexity < 20:
        return 1.0
    elif perplexity > 60:
        return 0.0
    else:
        # Linear interpolation between 20 and 60
        return round(1.0 - (perplexity - 20) / 40.0, 3)
