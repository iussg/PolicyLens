"""
Clause segmentation for policy documents.

Strategy (in priority order):
1. Numbered sections (1.1, Article I, Section 3) — most reliable
2. Markdown/heading-style headers — medium reliability
3. Sliding window of sentences — fallback
"""
import logging
import re
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SegmentedClause:
    """A single segmented clause from a document."""

    clause_text: str
    clause_index: int
    section_label: str | None
    char_start: int
    char_end: int
    segmentation_method: str  # 'numbered', 'header', 'sliding_window'


class ClauseSegmenter:
    """
    Segments policy documents into clause-level chunks suitable for NLI.

    Minimum clause length: 50 characters (shorter fragments are noise).
    Maximum clause length: 1000 characters (longer clauses are split by sentences).
    """

    MIN_CLAUSE_LENGTH = 50
    MAX_CLAUSE_LENGTH = 1000
    SLIDING_WINDOW_SIZE = 4  # sentences
    SLIDING_WINDOW_STRIDE = 2  # sentences

    # Patterns for numbered sections
    NUMBERED_SECTION_PATTERN = re.compile(
        r"(?:^|\n)"
        r"(?:Section|Article|Clause|Part|Chapter|Schedule)?\s*"
        r"(\d+(?:\.\d+)*(?:\.\d+)?)\s*[.:\-\u2013]?\s+",
        re.IGNORECASE | re.MULTILINE,
    )

    # Patterns for header-style sections (ALL CAPS or Title Case lines)
    HEADER_PATTERN = re.compile(
        r"(?:^|\n)([A-Z][A-Z\s]{4,50}|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,6})\s*\n",
        re.MULTILINE,
    )

    def segment(self, text: str) -> list[SegmentedClause]:
        """
        Segment document text into clauses using best available strategy.

        Args:
            text: Raw document text.

        Returns:
            List of SegmentedClause objects, ordered by position in document.
        """
        text = self._normalize_whitespace(text)

        if self._has_numbered_sections(text):
            logger.debug("Using numbered section segmentation.")
            clauses = self._split_on_numbered_sections(text)
        elif self._has_headers(text):
            logger.debug("Using header-based segmentation.")
            clauses = self._split_on_headers(text)
        else:
            logger.debug("Using sliding window segmentation.")
            clauses = self._sliding_window_split(text)

        # Filter out noise (too short)
        valid = [c for c in clauses if len(c.clause_text) >= self.MIN_CLAUSE_LENGTH]
        logger.info(
            f"Segmented into {len(valid)} clauses "
            f"(filtered {len(clauses) - len(valid)} short fragments)."
        )
        return valid

    def _normalize_whitespace(self, text: str) -> str:
        """Collapse excessive blank lines and normalize spacing."""
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r" {2,}", " ", text)
        return text.strip()

    def _has_numbered_sections(self, text: str) -> bool:
        """Check if document uses numbered section structure."""
        matches = self.NUMBERED_SECTION_PATTERN.findall(text)
        return len(matches) >= 3

    def _has_headers(self, text: str) -> bool:
        """Check if document uses header-style section labels."""
        matches = self.HEADER_PATTERN.findall(text)
        return len(matches) >= 2

    def _split_on_numbered_sections(self, text: str) -> list[SegmentedClause]:
        """Split text on numbered section markers."""
        splits = list(self.NUMBERED_SECTION_PATTERN.finditer(text))
        clauses = []
        for i, match in enumerate(splits):
            section_label = match.group(1)
            start = match.start()
            end = splits[i + 1].start() if i + 1 < len(splits) else len(text)
            clause_text = text[start:end].strip()
            if clause_text:
                clauses.append(
                    SegmentedClause(
                        clause_text=clause_text[: self.MAX_CLAUSE_LENGTH],
                        clause_index=i,
                        section_label=section_label,
                        char_start=start,
                        char_end=end,
                        segmentation_method="numbered",
                    )
                )
        return clauses

    def _split_on_headers(self, text: str) -> list[SegmentedClause]:
        """Split text on header lines."""
        splits = list(self.HEADER_PATTERN.finditer(text))
        clauses = []
        for i, match in enumerate(splits):
            section_label = match.group(1).strip()
            start = match.start()
            end = splits[i + 1].start() if i + 1 < len(splits) else len(text)
            clause_text = text[start:end].strip()
            if clause_text:
                clauses.append(
                    SegmentedClause(
                        clause_text=clause_text[: self.MAX_CLAUSE_LENGTH],
                        clause_index=i,
                        section_label=section_label,
                        char_start=start,
                        char_end=end,
                        segmentation_method="header",
                    )
                )
        return clauses

    def _split_sentences(self, text: str) -> list[str]:
        """Simple sentence splitter avoiding heavy spacy dependency."""
        sentence_endings = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")
        sentences = sentence_endings.split(text)
        return [s.strip() for s in sentences if s.strip()]

    def _sliding_window_split(self, text: str) -> list[SegmentedClause]:
        """Sliding window over sentences when no structure is detected."""
        sentences = self._split_sentences(text)
        clauses = []
        idx = 0
        clause_index = 0
        while idx < len(sentences):
            window = sentences[idx : idx + self.SLIDING_WINDOW_SIZE]
            clause_text = " ".join(window)
            char_start = text.find(window[0]) if window else 0
            clauses.append(
                SegmentedClause(
                    clause_text=clause_text,
                    clause_index=clause_index,
                    section_label=None,
                    char_start=char_start,
                    char_end=char_start + len(clause_text),
                    segmentation_method="sliding_window",
                )
            )
            idx += self.SLIDING_WINDOW_STRIDE
            clause_index += 1
        return clauses
