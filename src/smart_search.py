import json
import pickle
import re
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

DECISION_QUERY_TERMS = [
    "decide", "decided", "decision", "settle", "settled",
    "selected", "select", "choose", "chosen",
    "agreed", "agree", "final", "ultimately", "eventually"
]

DECISION_TERMS = [
    "final", "finally", "fix", "fixed", "decide", "decided",
    "decision", "selected", "select", "choose", "chosen",
    "agreed", "agree", "done", "rakhte hain", "kar dete",
    "karte hain", "final kar", "finalize", "finalised"
]


print("Loading model...")
model = SentenceTransformer(MODEL_NAME)

print("Loading FAISS index...")
index = faiss.read_index("data/chat.index")

with open("data/metadata.pkl", "rb") as f:
    metadata = pickle.load(f)


def tokenize(text):
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def is_decision_query(query):
    q = query.lower()
    return any(term in q for term in DECISION_QUERY_TERMS)


def decision_score(text):
    text = text.lower()

    score = 0

    for term in DECISION_TERMS:
        if term in text:
            score += 1

    # Actual decision statements are stronger than generic
    # "decide" discussion.
    if "rakhte hain" in text:
        score += 3

    if "kar dete" in text or "karte hain" in text:
        score += 2

    if "final?" in text:
        score += 1

    return score


def search(query, k=5):

    # Retrieve a larger candidate pool.
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    ).astype("float32")

    distances, indices = index.search(query_embedding, 100)

    decision_query = is_decision_query(query)

    candidates = []

    for semantic_score, idx in zip(distances[0], indices[0]):

        if idx < 0:
            continue

        item = metadata[idx]

        text = item["text"]

        dscore = decision_score(text)

        # Base semantic score
        final_score = float(semantic_score)

        if decision_query:

            # Decision language
            final_score += min(dscore, 3) * 0.06

            # Prefer actual affirmative decisions
            if "rakhte hain" in text.lower():
                final_score += 0.12

            if "final?" in text.lower():
                final_score += 0.04

        candidates.append({
            "id": item["id"],
            "sender": item["sender"],
            "timestamp": item["timestamp"],
            "text": text,
            "thread_id": item.get("thread_id"),
            "semantic": float(semantic_score),
            "decision": dscore,
            "final": final_score
        })

    candidates.sort(
        key=lambda x: x["final"],
        reverse=True
    )

    return candidates[:k]


if __name__ == "__main__":

    print("\n" + "=" * 70)
    print("SMART SEMANTIC SEARCH")
    print("=" * 70)

    print("\nType 'exit' to stop.\n")

    while True:

        query = input("Search: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = search(query)

        print("\nTOP RESULTS")
        print("-" * 70)

        for rank, r in enumerate(results, 1):

            print(
                f"\n#{rank} "
                f"[final={r['final']:.4f}] "
                f"[semantic={r['semantic']:.4f}] "
                f"[decision={r['decision']}]"
            )

            print(f"ID: {r['id']}")
            print(f"{r['sender']} ({r['timestamp']})")
            print(r["text"])

        print()