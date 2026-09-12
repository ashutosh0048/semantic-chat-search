import json
import pickle
import re
from collections import defaultdict

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


print("Loading model...")
model = SentenceTransformer(MODEL_NAME)

print("Loading FAISS index...")
index = faiss.read_index("data/chat.index")

with open("data/metadata.pkl", "rb") as f:
    metadata = pickle.load(f)


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def tokens(text):
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def is_decision_query(query):
    terms = [
        "decide", "decided", "decision",
        "settle", "settled",
        "selected", "select",
        "choose", "chosen",
        "agreed", "agree",
        "final", "ultimately", "eventually"
    ]

    q = query.lower()
    return any(term in q for term in terms)


def decision_score(text):
    text = text.lower()

    score = 0

    strong = [
        "rakhte hain",
        "kar dete",
        "karte hain",
        "final kar",
        "finalize",
        "finalised"
    ]

    medium = [
        "final",
        "finally",
        "fixed",
        "selected",
        "chosen",
        "agreed"
    ]

    for term in strong:
        if term in text:
            score += 3

    for term in medium:
        if term in text:
            score += 1

    return score


# ---------------------------------------------------------
# Build thread groups
# ---------------------------------------------------------

threads = defaultdict(list)

for item in metadata:
    thread_id = item.get("thread_id")

    if thread_id:
        threads[thread_id].append(item)


# ---------------------------------------------------------
# Search
# ---------------------------------------------------------

def search(query, k=5):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    ).astype("float32")

    # Retrieve a large semantic candidate pool.
    distances, indices = index.search(
        query_embedding,
        100
    )

    candidates = []

    # -----------------------------------------------------
    # Step 1: semantic candidates
    # -----------------------------------------------------

    for semantic_score, idx in zip(
        distances[0],
        indices[0]
    ):

        if idx < 0:
            continue

        item = metadata[idx]

        candidates.append({
            "id": item["id"],
            "sender": item["sender"],
            "timestamp": item["timestamp"],
            "text": item["text"],
            "thread_id": item.get("thread_id"),
            "semantic": float(semantic_score)
        })


    # -----------------------------------------------------
    # Step 2: identify relevant threads
    # -----------------------------------------------------

    thread_scores = defaultdict(float)

    for c in candidates:

        thread_id = c["thread_id"]

        if thread_id:
            thread_scores[thread_id] = max(
                thread_scores[thread_id],
                c["semantic"]
            )


    # -----------------------------------------------------
    # Step 3: rerank candidates
    # -----------------------------------------------------

    decision_query = is_decision_query(query)

    results = []

    for c in candidates:

        final_score = c["semantic"]

        thread_id = c["thread_id"]

        # Conversation coherence.
        if thread_id:
            thread_score = thread_scores[thread_id]

            # Small boost for being inside the most
            # semantically relevant conversation.
            final_score += thread_score * 0.25


        # Decision-aware scoring.
        if decision_query:

            dscore = decision_score(c["text"])

            final_score += min(dscore, 3) * 0.025

        else:
            dscore = 0


        c["decision"] = dscore
        c["thread_score"] = thread_scores.get(
            thread_id,
            0
        )
        c["final"] = final_score

        results.append(c)


    results.sort(
        key=lambda x: x["final"],
        reverse=True
    )

    return results[:k]


# ---------------------------------------------------------
# CLI
# ---------------------------------------------------------

if __name__ == "__main__":

    print("\n" + "=" * 70)
    print("THREAD-AWARE SEMANTIC SEARCH")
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
                f"[thread={r['thread_score']:.4f}]"
            )

            print(f"ID: {r['id']}")
            print(f"Thread: {r['thread_id']}")
            print(f"{r['sender']} ({r['timestamp']})")
            print(r["text"])

        print()