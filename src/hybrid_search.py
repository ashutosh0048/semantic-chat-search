import json
import re
import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIG
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CHAT_FILE = BASE_DIR / "data" / "chat.jsonl"
INDEX_FILE = BASE_DIR / "data" / "chat.index"
METADATA_FILE = BASE_DIR / "data" / "metadata.pkl"

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


# Words/phrases that often indicate a decision.
DECISION_TERMS = [
    "final",
    "finally",
    "fix",
    "fixed",
    "decide",
    "decided",
    "decision",
    "selected",
    "select",
    "choose",
    "chosen",
    "agreed",
    "agree",
    "done",
    "rakhte hain",
    "kar dete",
    "karte hain",
    "final kar",
    "finalize",
    "finalised",
]


# ============================================================
# LOAD
# ============================================================

print("Loading model...")

model = SentenceTransformer(MODEL_NAME)

print("Loading FAISS index...")

index = faiss.read_index(
    str(INDEX_FILE)
)

with open(METADATA_FILE, "rb") as f:
    messages = pickle.load(f)


# ============================================================
# HELPERS
# ============================================================

def contains_decision_language(text):

    text = text.lower()

    for term in DECISION_TERMS:

        if term in text:
            return True

    return False


def query_is_decision(query):

    query = query.lower()

    terms = [
        "decide",
        "decided",
        "decision",
        "settle",
        "settled",
        "selected",
        "select",
        "choose",
        "chosen",
        "agreed",
        "agree",
        "final",
        "ultimately",
        "eventually"
    ]

    return any(
        term in query
        for term in terms
    )


# ============================================================
# SEARCH
# ============================================================

def search(query, top_k=10):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    # Retrieve a larger candidate pool.
    scores, positions = index.search(
        query_embedding,
        100
    )

    candidates = []

    decision_query = query_is_decision(query)

    for score, position in zip(
        scores[0],
        positions[0]
    ):

        message = messages[position]

        semantic_score = float(score)

        decision_boost = 0.0

        if decision_query:

            if contains_decision_language(
                message["text"]
            ):

                decision_boost = 0.15

        final_score = (
            semantic_score
            + decision_boost
        )

        candidates.append({
            "message": message,
            "semantic_score": semantic_score,
            "decision_boost": decision_boost,
            "final_score": final_score
        })

    candidates.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

    return candidates[:top_k]


# ============================================================
# INTERACTIVE TEST
# ============================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 70)
    print("HYBRID / DECISION-AWARE SEARCH")
    print("=" * 70)

    print("\nType 'exit' to stop.\n")

    while True:

        query = input("Search: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = search(
            query,
            top_k=5
        )

        print("\nTOP RESULTS")
        print("-" * 70)

        for rank, result in enumerate(
            results,
            start=1
        ):

            message = result["message"]

            print(
                f"\n#{rank} "
                f"[final={result['final_score']:.4f}] "
                f"[semantic={result['semantic_score']:.4f}] "
                f"[decision={result['decision_boost']:.2f}]"
            )

            print(
                f"ID: {message['id']}"
            )

            print(
                f"{message['sender']} "
                f"({message['timestamp']})"
            )

            print(
                message["text"]
            )

        print("\n" + "-" * 70)
        