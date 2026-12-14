"""Section-aware, page-bounded recursive chunking.

Chunks never span two pages or two papers, so every chunk keeps an exact citation
(page number + section).  LangChain's ``RecursiveCharacterTextSplitter`` is used for
the recursive splitting so the chunking behaviour matches the documented defaults
(1000 characters, 175 overlap).
"""

from __future__ import annotations

from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.pdf_loader import LoadedDocument, detect_section
from schemas.models import Chunk


@dataclass
class ChunkerConfig:
    chunk_size: int = 1000
    chunk_overlap: int = 175
    min_chunk_chars: int = 120
    #: Sections that carry bibliography/acknowledgement noise rather than findings.
    skip_sections: frozenset[str] = frozenset({"References"})

    def __post_init__(self) -> None:
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")


def _sectionise(text: str, carried_section: str | None) -> tuple[list[tuple[int, str, str | None]], str | None]:
    """Split page text into (offset, block, section) groups by heading boundaries."""
    offsets: list[int] = []
    position = 0
    for line in text.splitlines(keepends=True):
        offsets.append(position)
        position += len(line)

    groups: list[tuple[int, str, str | None]] = []
    current_section = carried_section
    block_start = 0
    block_lines: list[str] = []

    def flush(end_offset: int) -> None:
        nonlocal block_start, block_lines
        block = "".join(block_lines)
        if block.strip():
            groups.append((block_start, block, current_section))
        block_lines = []
        block_start = end_offset

    for line, offset in zip(text.splitlines(keepends=True), offsets):
        heading = detect_section(line)
        if heading is not None and heading != current_section and block_lines:
            flush(offset)
            current_section = heading
        elif heading is not None and heading != current_section:
            current_section = heading
            block_start = offset
        block_lines.append(line)
    flush(len(text))
    if not groups and text.strip():
        groups.append((0, text, current_section))
    return groups, current_section


def chunk_document(
    document: LoadedDocument,
    paper_id: str,
    config: ChunkerConfig | None = None,
) -> list[Chunk]:
    config = config or ChunkerConfig()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator=True,
        length_function=len,
    )

    chunks: list[Chunk] = []
    order = 0
    carried: str | None = None
    for page in document.pages:
        if not page.text.strip():
            continue
        groups, carried = _sectionise(page.text, carried)
        page_chunk_index = 0
        for _offset, block, section in groups:
            if section in config.skip_sections:
                # Bibliography entries are not evidence for research claims.
                continue
            for piece in splitter.split_text(block):
                piece = piece.strip()
                if len(piece) < config.min_chunk_chars:
                    # Merge tiny fragments into the previous chunk of the same page when possible.
                    if chunks and chunks[-1].page_number == page.page_number:
                        previous = chunks[-1]
                        merged = f"{previous.text} {piece}".strip()
                        if len(merged) <= config.chunk_size + config.chunk_overlap:
                            chunks[-1] = previous.model_copy(update={"text": merged})
                            continue
                    if len(piece.strip()) < 40:
                        continue
                chunks.append(
                    Chunk(
                        chunk_id=f"{paper_id}-p{page.page_number}-c{page_chunk_index}",
                        paper_id=paper_id,
                        paper_title=document.title,
                        page_number=page.page_number,
                        printed_page_label=page.printed_label,
                        section=section,
                        text=piece,
                        order_index=order,
                    )
                )
                page_chunk_index += 1
                order += 1
    return chunks
