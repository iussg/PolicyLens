"""
Natural language explanation generator for detected contradictions.
Uses Ollama (Mistral-7B-Instruct) to generate structured JSON explanations.
"""
import json
import logging
from dataclasses import dataclass

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

EXPLANATION_PROMPT_TEMPLATE = """You are a compliance and policy expert.

Two policy clauses have been flagged as potentially contradictory.

Clause A
Document: {doc_a_title} (effective {doc_a_date})
Section: {section_a}
Text: "{clause_a}"

Clause B
Document: {doc_b_title} (effective {doc_b_date})
Section: {section_b}
Text: "{clause_b}"

Classifier contradiction probability: {confidence:.1%}

Analyze carefully. Respond ONLY with valid JSON, no other text:
{{
  "is_contradiction": true or false,
  "severity": "critical" or "major" or "minor",
  "plain_english_explanation": "2-3 sentence explanation for a business user",
  "legal_analysis": "1-2 sentence technical analysis of the conflict",
  "contradiction_type": "direct_conflict" or "scope_overlap" or "temporal_conflict" or "definitional_conflict",
  "suggested_resolution": "one concrete action to resolve",
  "affected_stakeholders": ["list", "of", "groups"]
}}

Severity guide:
- critical: creates legal liability or regulatory non-compliance
- major: creates operational confusion or conflicting employee obligations
- minor: terminology inconsistency or edge case ambiguity
"""


@dataclass
class ContradictionExplanation:
    """Structured explanation of a detected contradiction."""

    is_contradiction: bool
    severity: str
    plain_english_explanation: str
    legal_analysis: str
    contradiction_type: str
    suggested_resolution: str
    affected_stakeholders: list[str]


class ContradictionExplainer:
    """Generates natural language explanations using Mistral-7B via Ollama."""

    def explain(
        self,
        clause_a: str,
        clause_b: str,
        doc_a_title: str,
        doc_b_title: str,
        section_a: str | None,
        section_b: str | None,
        doc_a_date: str,
        doc_b_date: str,
        contradiction_prob: float,
    ) -> ContradictionExplanation | None:
        """
        Generate a structured explanation for a contradiction pair.

        Args:
            clause_a: First clause text.
            clause_b: Second clause text.
            doc_a_title: Title of document containing clause_a.
            doc_b_title: Title of document containing clause_b.
            section_a: Section label for clause_a.
            section_b: Section label for clause_b.
            doc_a_date: Effective date string for doc_a.
            doc_b_date: Effective date string for doc_b.
            contradiction_prob: NLI contradiction probability (0-1).

        Returns:
            ContradictionExplanation or None if LLM call fails.
        """
        prompt = EXPLANATION_PROMPT_TEMPLATE.format(
            doc_a_title=doc_a_title,
            doc_a_date=doc_a_date,
            section_a=section_a or "General",
            clause_a=clause_a[:500],
            doc_b_title=doc_b_title,
            doc_b_date=doc_b_date,
            section_b=section_b or "General",
            clause_b=clause_b[:500],
            confidence=contradiction_prob,
        )

        try:
            response = httpx.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1},  # Low temp for structured output
                },
                timeout=60.0,
            )
            response.raise_for_status()
            raw_text = response.json()["response"].strip()

            # Extract JSON even if wrapped in markdown code blocks
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```")[1].split("```")[0].strip()

            parsed = json.loads(raw_text)
            return ContradictionExplanation(
                is_contradiction=parsed.get("is_contradiction", True),
                severity=parsed.get("severity", "minor"),
                plain_english_explanation=parsed.get("plain_english_explanation", ""),
                legal_analysis=parsed.get("legal_analysis", ""),
                contradiction_type=parsed.get("contradiction_type", "direct_conflict"),
                suggested_resolution=parsed.get("suggested_resolution", ""),
                affected_stakeholders=parsed.get("affected_stakeholders", []),
            )
        except (httpx.HTTPError, json.JSONDecodeError, KeyError) as e:
            logger.error(f"Explainer failed: {e}")
            return None
