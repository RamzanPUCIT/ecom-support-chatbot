"""Knowledge-base retriever.

Markdown files are split into sections (one per '##' heading) so each answer can
cite the exact policy it came from. Retrieval uses TF-IDF with word + character
n-grams: no GPU, no paid embedding API, and it handles typos well. It can be
swapped for vector embeddings (FAISS / pgvector) without changing the bot.
"""
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack


@dataclass
class Chunk:
    source: str   # file name, e.g. returns.md
    section: str  # heading, e.g. Return window
    text: str


def load_chunks(knowledge_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(knowledge_dir.glob("*.md")):
        section, lines = "Overview", []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                if "".join(lines).strip():
                    chunks.append(Chunk(path.name, section, "\n".join(lines).strip()))
                section, lines = line[3:].strip(), []
            elif not line.startswith("# "):
                lines.append(line)
        if "".join(lines).strip():
            chunks.append(Chunk(path.name, section, "\n".join(lines).strip()))
    return chunks


class Retriever:
    def __init__(self, knowledge_dir: Path):
        self.chunks = load_chunks(knowledge_dir)
        docs = [f"{c.section} {c.section} {c.text}" for c in self.chunks]
        self.word_vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.matrix = hstack([self.word_vec.fit_transform(docs), self.char_vec.fit_transform(docs)]).tocsr()

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        q = hstack([self.word_vec.transform([query]), self.char_vec.transform([query])])
        scores = cosine_similarity(q, self.matrix)[0] / 2 ** 0.5
        best = scores.argsort()[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in best]
