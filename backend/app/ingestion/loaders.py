"""Document loaders for PDF, DOCX, and plain text files."""
import logging
from dataclasses import dataclass
from pathlib import Path

import pdfplumber
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


@dataclass
class LoadedDocument:
    """Raw loaded document with extracted text and source metadata."""

    raw_text: str
    source_path: str
    file_type: str  # 'pdf', 'docx', 'txt'
    page_count: int | None = None
    extraction_confidence: float = 1.0  # lower for scanned PDFs


class PolicyLoader:
    """Loads policy documents from various file formats into raw text."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

    def load(self, file_path: str | Path) -> LoadedDocument:
        """
        Load a document file and extract its raw text.

        Args:
            file_path: Path to the document file.

        Returns:
            LoadedDocument with extracted text and metadata.

        Raises:
            ValueError: If file format is not supported.
            FileNotFoundError: If file does not exist.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported format: {path.suffix}. "
                f"Supported: {self.SUPPORTED_EXTENSIONS}"
            )
        loader_map = {
            ".pdf": self._load_pdf,
            ".docx": self._load_docx,
            ".txt": self._load_txt,
        }
        return loader_map[path.suffix.lower()](path)

    def _load_pdf(self, path: Path) -> LoadedDocument:
        """Extract text from PDF using pdfplumber."""
        pages = []
        with pdfplumber.open(path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
        raw_text = "\n\n".join(pages)
        confidence = 1.0 if pages else 0.0
        logger.info(
            f"Loaded PDF: {path.name}, {page_count} pages, {len(raw_text)} chars"
        )
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="pdf",
            page_count=page_count,
            extraction_confidence=confidence,
        )

    def _load_docx(self, path: Path) -> LoadedDocument:
        """Extract text from DOCX preserving paragraph structure."""
        doc = DocxDocument(str(path))
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        raw_text = "\n\n".join(paragraphs)
        logger.info(f"Loaded DOCX: {path.name}, {len(paragraphs)} paragraphs")
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="docx",
        )

    def _load_txt(self, path: Path) -> LoadedDocument:
        """Load plain text file."""
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="txt",
        )
