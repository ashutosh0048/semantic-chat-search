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
# Group all messages by thread
# ---------------------------------------------------------

threads = defaultdict(list)

for item in metadata:
    thread_id = item.get("thread_id")

    if thread_id:
        threads[thread_id].append(item)


# Sort each thread chronologically
for thread_id in threads:
    threads[thread_id].sort(
        key=lambda x: x["timestamp"]
    )


# ---------------------------------------------------------
# Query type
# ---------------------------------------------------------

def is_decision_query(query):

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

    q = query.lower()

    return any(term in q for term in terms)


# ---------------------------------------------------------
# Detect strong decision statements
# ---------------------------------------------------------

def decision_strength(text):

    t = text.lower()

    score = 0

    # Strong affirmative decisions
    strong = [
        "rakhte hain",
        "final karte hain",
        "final kar",
        "kar dete hain",
        "karte hain",
        "fix karte hain",
        "fixed",
        "finalize",
        "finalised",
        "chosen",
        "selected"
    ]

    for term in strong:
        if term in t:
            score += 5

    # Medium signals
    medium = [
        "agreed",
        "agree",
        "final",
        "done",
        "confirmed",
        "confirm"
    ]

    for term in medium:
        if term in t:
            score += 2

    # Questions should NOT be treated as final decisions.
    if "?" in text:
        score -= 3

    return score


# ---------------------------------------------------------
# Semantic similarity helper
# ---------------------------------------------------------

def semantic_similarity(query, messages):

    if not messages:
        return []

    texts = [
        m["text"]
        for m in messages
    ]

    embeddings = model.encode(
        [query] + texts,
        normalize_embeddings=True
    ).astype("float32")

    query_vector = embeddings[0]
    message_vectors = embeddings[1:]

    scores = np.dot(
        message_vectors,
        query_vector
    )

    return scores


# ---------------------------------------------------------
# Find relevant threads
# ---------------------------------------------------------

def find_relevant_threads(query):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    ).astype("float32")

    distances, indices = index.search(
        query_embedding,
        100
    )

    thread_scores = defaultdict(float)

    for score, idx in zip(
        distances[0],
        indices[0]
    ):

        if idx < 0:
            continue

        item = metadata[idx]

        thread_id = item.get("thread_id")

        if thread_id:

            thread_scores[thread_id] = max(
                thread_scores[thread_id],
                float(score)
            )

    ranked = sorted(
        thread_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return ranked


# ---------------------------------------------------------
# Main search
# ---------------------------------------------------------

def search(query, k=5):

    ranked_threads = find_relevant_threads(query)

    if not ranked_threads:
        return []

    # Take the best few relevant conversations.
    selected_threads = ranked_threads[:3]

    candidates = []

    for thread_id, thread_score in selected_threads:

        messages = threads[thread_id]

        similarities = semantic_similarity(
            query,
            messages
        )

        for message, semantic_score in zip(
            messages,
            similarities
        ):

            final_score = float(semantic_score)

            if is_decision_query(query):

                dscore = decision_strength(
                    message["text"]
                )

                final_score += dscore * 0.035

            else:

                dscore = 0

            candidates.append({
                "id": message["id"],
                "sender": message["sender"],
                "timestamp": message["timestamp"],
                "text": message["text"],
                "thread_id": thread_id,
                "thread_score": thread_score,
                "semantic": float(semantic_score),
                "decision": dscore,
                "final": final_score
            })


    candidates.sort(
        key=lambda x: x["final"],
        reverse=True
    )

    return candidates[:k]


# ---------------------------------------------------------
# Context
# ---------------------------------------------------------

def get_context(result, window=3):

    thread_id = result["thread_id"]

    messages = threads[thread_id]

    position = None

    for i, message in enumerate(messages):

        if message["id"] == result["id"]:
            position = i
            break

    if position is None:
        return []

    start = max(
        0,
        position - window
    )

    end = min(
        len(messages),
        position + window + 1
    )

    return messages[start:end]


# ---------------------------------------------------------
# CLI
# ---------------------------------------------------------

if __name__ == "__main__":

    print("\n" + "=" * 70)
    print("FINAL THREAD-AWARE SEARCH")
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
            print(f"Thread: {r['thread_id']}")
            print(f"{r['sender']} ({r['timestamp']})")
            print(r["text"])

        print()