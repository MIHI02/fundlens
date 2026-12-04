"""Stage 2, step 1: read a document (PDF or HTML) and pull out its text, page by page.

Run with: python loader.py data/blackstoneannual.html
"""

import re
import sys

from bs4 import BeautifulSoup
from pypdf import PdfReader


def load_pdf(path):
    """Return a list of pages, each a dict like {"page": 1, "text": "..."}.

    We keep the page number with the text so that later, when Claude answers
    a question, it can say which page the answer came from (a citation).
    """
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):  # count pages from 1, like a human
        text = page.extract_text() or ""  # a page with only images has no text
        pages.append({"page": number, "text": text.strip()})
    return pages


# SEC filings mark where each printed page starts with a style like
# <div style="page-break-before: always">. This pattern finds those tags.
PAGE_BREAK = re.compile(r"<[^>]*page-break-before:\s*always[^>]*>", re.IGNORECASE)

# SEC filings also hide a big block of machine-readable data (XBRL) at the top
# inside <ix:header>. People never see it, so we cut it out.
HIDDEN_XBRL = re.compile(r"<ix:header>.*?</ix:header>", re.IGNORECASE | re.DOTALL)


def html_to_text(html):
    """Turn a piece of HTML into plain, readable text."""
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(separator=" ")
    text = re.sub(r"[ \t\xa0]+", " ", text)  # many spaces -> one space
    text = re.sub(r"\s*\n\s*", "\n", text)  # remove blank lines
    return text.strip()


def load_html(path):
    """Same output as load_pdf, but for an HTML filing split at its page breaks."""
    with open(path, encoding="utf-8", errors="ignore") as f:
        html = f.read()
    html = HIDDEN_XBRL.sub("", html)

    # Cut the HTML just before each page-break tag. Each piece is one printed page.
    starts = [0] + [m.start() for m in PAGE_BREAK.finditer(html)]
    ends = starts[1:] + [len(html)]

    pages = []
    for number, (start, end) in enumerate(zip(starts, ends), start=1):
        pages.append({"page": number, "text": html_to_text(html[start:end])})
    return pages


def load_document(path):
    """Pick the right loader based on the file extension."""
    if path.lower().endswith(".pdf"):
        return load_pdf(path)
    if path.lower().endswith((".html", ".htm")):
        return load_html(path)
    raise ValueError(f"Don't know how to read {path}. Use a .pdf or .html file.")


if __name__ == "__main__":
    # This block runs only when you run this file directly, not when another file imports it.
    path = sys.argv[1] if len(sys.argv) > 1 else "data/blackstoneannual.html"
    pages = load_document(path)

    total_chars = sum(len(p["text"]) for p in pages)
    print(f"Loaded {len(pages)} pages, {total_chars:,} characters of text.")
    print(f"That's roughly {total_chars // 4:,} tokens (1 token is about 4 characters).\n")

    # Show the first 5 pages and the page with the most text.
    biggest = max(pages, key=lambda p: len(p["text"]))
    for p in pages[:5] + [biggest]:
        preview = p["text"][:150].replace("\n", " ")
        print(f"--- Page {p['page']} ({len(p['text']):,} chars) ---")
        print(preview + ("..." if len(p["text"]) > 150 else ""))
        print()
