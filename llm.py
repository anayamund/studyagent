"""PDF -> chunks -> flashcards/MCQs (Claude API, structured JSON) -> validation."""
import os
import re
from difflib import SequenceMatcher
from typing import Literal

import anthropic
from pydantic import BaseModel
from pypdf import PdfReader

MODEL = os.getenv("STUDY_MODEL", "claude-haiku-5-5")


class Item(BaseModel):
    kind: Literal["flashcard", "mcq"]
    topic: str
    question: str
    answer: str
    options: list[str]  # 4 for mcq, empty for flashcard
    source_quote: str   # exact sentence from the notes


class ItemSet(BaseModel):
    items: list[Item]


class Verdict(BaseModel):
    supported: bool
    reason: str


def read_pdf(file, max_pages: int = 10) -> str:
    pages = PdfReader(file).pages[:max_pages]
    return "\n".join(page.extract_text() or "" for page in pages)


def chunk(text: str, size: int = 3000, overlap: int = 200) -> list[str]:
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step) if text[i:i + size].strip()]


def ask(prompt: str, schema):
    response = anthropic.Anthropic().messages.parse(
        model=MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
        output_format=schema,
    )
    if response.parsed_output is None:
        raise ValueError(f"No structured output (stop_reason={response.stop_reason})")
    return response.parsed_output


def generate(part: str) -> list[Item]:
    prompt = f"""Create study items from the notes below: 4 flashcards and 4 MCQs.
Rules:
- Use only facts stated in the notes.
- topic: short label (2-4 words), reused across related items.
- MCQ: exactly 4 options, one correct; answer must equal that option.
- Flashcard: options must be empty.
- source_quote: copy the supporting sentence word for word.

<notes>
{part}
</notes>"""
    return ask(prompt, ItemSet).items


def norm(s: str) -> str:
    return " ".join(re.findall(r"\w+", s.lower()))


def is_duplicate(question: str, seen: list[str], threshold: float = 0.85) -> bool:
    q = norm(question)
    return any(SequenceMatcher(None, q, norm(s)).ratio() >= threshold for s in seen)


def cheap_check(item: Item, source: str, seen: list[str]) -> str | None:
    """Rule-based checks. Returns a rejection reason, or None if it passes."""
    quote = norm(item.source_quote)
    if len(quote.split()) < 4 or quote not in norm(source):
        return "unsupported: quote not in notes"
    if item.kind == "mcq" and (len(set(item.options)) != 4 or item.answer not in item.options):
        return "bad options"
    if is_duplicate(item.question, seen):
        return "duplicate"
    return None


def judge(item: Item) -> bool:
    """Second LLM call: does the quote really support the answer?"""
    prompt = (f"Quote: {item.source_quote}\nQuestion: {item.question}\nAnswer: {item.answer}\n"
              "Is the answer fully supported by the quote alone?")
    return ask(prompt, Verdict).supported


def build(text: str, seen: list[str], max_chunks: int = 6) -> tuple[list[Item], dict[str, int]]:
    kept, rejected, seen = [], {}, list(seen)
    for part in chunk(text)[:max_chunks]:
        for item in generate(part):
            reason = cheap_check(item, part, seen)
            if reason is None and not judge(item):
                reason = "unsupported: failed judge"
            if reason:
                rejected[reason] = rejected.get(reason, 0) + 1
            else:
                kept.append(item)
                seen.append(item.question)
    return kept, rejected
