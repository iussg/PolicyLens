"""Tests for ClauseSegmenter."""
import pytest

from app.ingestion.segmenter import ClauseSegmenter


@pytest.fixture
def segmenter():
    """Return a ClauseSegmenter instance."""
    return ClauseSegmenter()


NUMBERED_DOC = """
1.1 Data Collection
The company collects personal data including name, email, and usage data
to provide its services. Collection is limited to what is necessary.

1.2 Data Retention
All personal data will be retained for a maximum of 7 years following
the end of the customer relationship. Data may be retained longer if
required by applicable law.

1.3 Data Deletion
Upon customer request, personal data will be deleted within 30 days.
Exceptions apply where retention is required by law or regulation.
"""

PLAIN_DOC = """This is the first sentence about data privacy. The company collects
information. Users have rights. We retain data. This policy governs usage.
Contact us for questions. Deletion requests are handled promptly. We comply
with GDPR. Data is processed lawfully.
"""


def test_numbered_section_detection(segmenter: ClauseSegmenter) -> None:
    """Test that numbered sections are detected and segmented correctly."""
    clauses = segmenter.segment(NUMBERED_DOC)
    assert len(clauses) >= 3
    assert all(c.segmentation_method == "numbered" for c in clauses)
    assert any("1.1" in (c.section_label or "") for c in clauses)


def test_sliding_window_fallback(segmenter: ClauseSegmenter) -> None:
    """Test that sliding window is used when no structured headings exist."""
    clauses = segmenter.segment(PLAIN_DOC)
    assert len(clauses) >= 1
    assert all(c.segmentation_method == "sliding_window" for c in clauses)


def test_minimum_length_filter(segmenter: ClauseSegmenter) -> None:
    """Test that clauses shorter than MIN_CLAUSE_LENGTH are filtered out."""
    short_doc = "Short. Tiny. Ok."
    clauses = segmenter.segment(short_doc)
    assert all(len(c.clause_text) >= segmenter.MIN_CLAUSE_LENGTH for c in clauses)


def test_clause_indices_are_sequential(segmenter: ClauseSegmenter) -> None:
    """Test that clause indices are sequential starting from 0."""
    clauses = segmenter.segment(NUMBERED_DOC)
    indices = [c.clause_index for c in clauses]
    assert indices == list(range(len(indices)))


def test_section_labels_present_for_numbered(segmenter: ClauseSegmenter) -> None:
    """Test that section labels are extracted for numbered sections."""
    clauses = segmenter.segment(NUMBERED_DOC)
    labeled = [c for c in clauses if c.section_label is not None]
    assert len(labeled) >= 3


def test_char_positions_are_valid(segmenter: ClauseSegmenter) -> None:
    """Test that char_start and char_end are non-negative integers."""
    clauses = segmenter.segment(NUMBERED_DOC)
    for clause in clauses:
        assert clause.char_start >= 0
        assert clause.char_end >= clause.char_start
