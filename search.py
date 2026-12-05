"""Stage 2, step 2: find the pages that best match a question, using BM25 keyword search.

Run with: python search.py "What was Blackstone's total assets under management?"

How BM25 scores a page for a question:
  1. Split the question into words ("terms").
  2. For each term, count how often it appears on the page. More often = better,
     but with diminishing returns (the 10th mention adds less than the 1st).
  3. Rare terms count more than common ones. "AUM" appearing on a page tells you
     a lot; "the" tells you nothing. This weight is called IDF.
  4. Short pages get a small boost, so long pages don't win just by having more words.
"""

import math
import re
import sys
from collections import Counter

from loader import load_document

# Very common words that carry no meaning for search.
STOPWORDS = set(
    "a an and are as at be by for from has have how in is it its of on or that the "
    "this to was were what when where which who why will with did does do our we".split()
)


def tokenize(text):
    """Lowercase the text and split it into words, dropping stopwords."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS]


class BM25:
    # k1 controls how fast repeated words stop adding score; b controls the length boost.
    # These are the standard default values.
    def __init__(self, pages, k1=1.5, b=0.75):
        self.pages = pages
        self.k1 = k1
        self.b = b
        self.page_words = [Counter(tokenize(p["text"])) for p in pages]  # word counts per page
        self.page_lengths = [sum(c.values()) for c in self.page_words]
        self.avg_length = sum(self.page_lengths) / len(pages)

        # How many pages contain each word? Used for the IDF (rarity) weight.
        pages_with_word = Counter()
        for counts in self.page_words:
            pages_with_word.update(counts.keys())
        n = len(pages)
        self.idf = {
            word: math.log(1 + (n - df + 0.5) / (df + 0.5))
            for word, df in pages_with_word.items()
        }

    def score(self, query_terms, i):
        """Score page number i (0-based) for the given query terms."""
        counts = self.page_words[i]
        length_ratio = self.page_lengths[i] / self.avg_length
        total = 0.0
        for term in query_terms:
            tf = counts.get(term, 0)  # term frequency: how often the word is on this page
            if tf == 0:
                continue
            saturation = tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * length_ratio))
            total += self.idf[term] * saturation
        return total

    def search(self, question, top_k=5):
        """Return the top_k pages for a question, best first, each with its score."""
        terms = tokenize(question)
        scored = [(self.score(terms, i), page) for i, page in enumerate(self.pages)]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [{"score": s, **page} for s, page in scored[:top_k] if s > 0]


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "What was total assets under management?"
    pages = load_document("data/blackstoneannual.html")
    index = BM25(pages)

    print(f"Question: {question}")
    print(f"Search terms: {tokenize(question)}\n")
    for result in index.search(question):
        preview = result["text"][:200].replace("\n", " ")
        print(f"Page {result['page']:>3}  score {result['score']:.2f}  |  {preview}...\n")
