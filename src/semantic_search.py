import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CHAT_FILE = BASE_DIR / "data" / "chat.jsonl"
INDEX_FILE = BASE_DIR / "data" / "chat.index"
METADATA_FILE = BASE_DIR / "data" / "metadata.pkl"


# ============================================================
# MODEL
# ============================================================

# Multilingual model so that English + Hindi/Hinglish
# have a better chance of being represented semantically.

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


# ============================================================
# LOAD CHAT
# ============================================================

def load_messages():

    messages = []

    with open(CHAT_FILE, "r", encoding="utf-8") as f:

        for line in f:
            messages.append(json.loads(line))

    return messages


# ============================================================
# CREATE EMBEDDINGS
# ============================================================

def create_embeddings(messages, model):

    texts = [
        message["text"]
        for message in messages
    ]

    print("\nCreating embeddings...")
    print(f"Messages: {len(texts)}")
    print("This may take a little while the first time.\n")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    return np.asarray(embeddings, dtype="float32")


# ============================================================
# BUILD FAISS INDEX
# ============================================================

def build_index(embeddings):

    dimension = embeddings.shape[1]

    print(f"\nEmbedding dimension: {dimension}")

    # Because embeddings are normalized, inner product
    # is equivalent to cosine similarity.

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    print(f"FAISS index contains: {index.ntotal} vectors")

    return index


# ============================================================
# SAVE
# ============================================================

def save_index(index, messages):

    faiss.write_index(index, str(INDEX_FILE))

    with open(METADATA_FILE, "wb") as f:
        pickle.dump(messages, f)

    print("\nSaved:")
    print(f"  FAISS index : {INDEX_FILE}")
    print(f"  Metadata    : {METADATA_FILE}")


# ============================================================
# SEARCH
# ============================================================

def search(query, model, index, messages, top_k=5):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for score, index_position in zip(scores[0], indices[0]):

        message = messages[index_position].copy()

        message["score"] = float(score)

        results.append(message)

    return results


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("SEMANTIC CHAT SEARCH")
    print("=" * 70)

    # --------------------------------------------------------
    # Load model
    # --------------------------------------------------------

    print("\nLoading embedding model...")
    print(f"Model: {MODEL_NAME}")

    model = SentenceTransformer(MODEL_NAME)

    print("Model loaded.")

    # --------------------------------------------------------
    # Load messages
    # --------------------------------------------------------

    messages = load_messages()

    print(f"\nLoaded {len(messages)} messages.")

    # --------------------------------------------------------
    # Create embeddings
    # --------------------------------------------------------

    embeddings = create_embeddings(
        messages,
        model
    )

    # --------------------------------------------------------
    # Build FAISS
    # --------------------------------------------------------

    index = build_index(embeddings)

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    save_index(
        index,
        messages
    )

    # --------------------------------------------------------
    # Interactive search
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("SEARCH READY")
    print("=" * 70)

    print("\nTry a query.")
    print("Type 'exit' to stop.\n")

    while True:

        query = input("Search: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = search(
            query,
            model,
            index,
            messages,
            top_k=5
        )

        print("\nTOP RESULTS")
        print("-" * 70)

        for rank, result in enumerate(results, start=1):

            print(
                f"\n#{rank} "
                f"[score={result['score']:.4f}]"
            )

            print(
                f"ID: {result['id']}"
            )

            print(
                f"{result['sender']} "
                f"({result['timestamp']})"
            )

            print(
                f"{result['text']}"
            )

        print("\n" + "-" * 70)