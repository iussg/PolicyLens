"""
Contradiction classifier using DeBERTa-v3 NLI.

Labels:
  0 = contradiction
  1 = neutral
  2 = entailment

In zero-shot mode: uses cross-encoder/nli-deberta-v3-large off the shelf.
In fine-tuned mode: loads local checkpoint.
"""
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)



@dataclass
class ContradictionResult:
    """Result of a contradiction classification between two clauses."""

    label: str  # 'entailment', 'neutral', 'contradiction'
    entailment_prob: float
    neutral_prob: float
    contradiction_prob: float
    confidence: float  # max probability

    @property
    def is_contradiction(self) -> bool:
        """Return True if the classified label is contradiction."""
        return self.label == "contradiction"


class ContradictionClassifier:
    """
    Binary/ternary NLI classifier for policy clause pairs.

    Uses DeBERTa-v3-large fine-tuned on NLI as backbone.
    Supports both zero-shot (pretrained) and fine-tuned (domain-adapted) modes.
    """

    LABEL_MAP = {0: "entailment", 1: "neutral", 2: "contradiction"}
    # DeBERTa NLI models use: 0=contradiction, 1=neutral, 2=entailment
    CROSS_ENCODER_LABEL_MAP = {0: "contradiction", 1: "neutral", 2: "entailment"}

    def __init__(self, model_path: str | None = None):
        """
        Initialize classifier.

        Args:
            model_path: Path to fine-tuned checkpoint. If None, uses
                       cross-encoder/nli-deberta-v3-large (zero-shot).
        """
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        model_name = model_path or "cross-encoder/nli-deberta-v3-large"
        logger.info(f"Loading NLI classifier: {model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.eval()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self._torch = torch
        self.label_map = (
            self.CROSS_ENCODER_LABEL_MAP if model_path is None else self.LABEL_MAP
        )
        logger.info(f"Classifier ready on {self.device}")


    def predict(self, clause_a: str, clause_b: str) -> ContradictionResult:
        """
        Classify the relationship between two clauses.

        Args:
            clause_a: First policy clause text.
            clause_b: Second policy clause text.

        Returns:
            ContradictionResult with label and probabilities.
        """
        inputs = self.tokenizer(
            clause_a,
            clause_b,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True,
        ).to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits

        probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()

        # Map probabilities to labels (order depends on model)
        prob_dict = {self.label_map[i]: float(probs[i]) for i in range(3)}
        label = max(prob_dict, key=lambda k: prob_dict[k])

        return ContradictionResult(
            label=label,
            entailment_prob=prob_dict["entailment"],
            neutral_prob=prob_dict["neutral"],
            contradiction_prob=prob_dict["contradiction"],
            confidence=prob_dict[label],
        )

    def predict_batch(
        self,
        pairs: list[tuple[str, str]],
        batch_size: int = 16,
    ) -> list[ContradictionResult]:
        """
        Classify multiple clause pairs efficiently.

        Args:
            pairs: List of (clause_a, clause_b) tuples.
            batch_size: Inference batch size.

        Returns:
            List of ContradictionResult in same order as input.
        """
        results = []
        for i in range(0, len(pairs), batch_size):
            batch = pairs[i : i + batch_size]
            batch_a = [p[0] for p in batch]
            batch_b = [p[1] for p in batch]
            inputs = self.tokenizer(
                batch_a,
                batch_b,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            ).to(self.device)
            with torch.no_grad():
                logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=-1).cpu().numpy()
            for prob_row in probs:
                prob_dict = {self.label_map[i]: float(prob_row[i]) for i in range(3)}
                label = max(prob_dict, key=lambda k: prob_dict[k])
                results.append(
                    ContradictionResult(
                        label=label,
                        entailment_prob=prob_dict["entailment"],
                        neutral_prob=prob_dict["neutral"],
                        contradiction_prob=prob_dict["contradiction"],
                        confidence=prob_dict[label],
                    )
                )
        return results
