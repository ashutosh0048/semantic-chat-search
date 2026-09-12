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
QUERY_FILE = BASE_DIR / "data" / "queries.json"

INDEX_FILE = BASE_DIR / "data" / "chat.index"
METADATA_FILE = BASE_DIR / "data" / "metadata.pkl"


MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


# ============================================================
# LOAD DATA
# ============================================================

print("Loading model...")

model = SentenceTransformer(MODEL_NAME)

print("Loading FAISS index...")

index = faiss.read_index(str(INDEX_FILE))

with open(METADATA_FILE, "rb") as f:
    messages = pickle.load(f)

with open(QUERY_FILE, "r", encoding="utf-8") as f:
    queries = json.load(f)


# ============================================================
# SEARCH
# ============================================================

def search(query, top_k=5):

    embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    embedding = np.asarray(
        embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        embedding,
        top_k
    )

    results = []

    for score, position in zip(scores[0], indices[0]):

        results.append({
            "message": messages[position],
            "score": float(score)
        })

    return results


# ============================================================
# EVALUATION
# ============================================================

results = []

correct_at_1 = 0
correct_at_3 = 0
correct_at_5 = 0

hard_correct_at_1 = 0
hard_correct_at_3 = 0
hard_correct_at_5 = 0

hard_total = 0


print("\n")
print("=" * 80)
print("RUNNING EVALUATION")
print("=" * 80)


for query_data in queries:

    query = query_data["query"]
    answer_id = query_data["answer_id"]
    is_hard = query_data["hard"]

    search_results = search(
        query,
        top_k=5
    )

    returned_ids = [
        result["message"]["id"]
        for result in search_results
    ]

    hit_1 = answer_id in returned_ids[:1]
    hit_3 = answer_id in returned_ids[:3]
    hit_5 = answer_id in returned_ids[:5]

    if hit_1:
        correct_at_1 += 1

    if hit_3:
        correct_at_3 += 1

    if hit_5:
        correct_at_5 += 1

    if is_hard:

        hard_total += 1

        if hit_1:
            hard_correct_at_1 += 1

        if hit_3:
            hard_correct_at_3 += 1

        if hit_5:
            hard_correct_at_5 += 1

    results.append({
        "query_id": query_data["query_id"],
        "query": query,
        "answer_id": answer_id,
        "hard": is_hard,
        "top_results": returned_ids,
        "hit_at_1": hit_1,
        "hit_at_3": hit_3,
        "hit_at_5": hit_5
    })

    status = "✓" if hit_1 else "✗"

    print(
        f"{status} "
        f"Q{query_data['query_id']:02d} "
        f"| {query}"
    )


# ============================================================
# METRICS
# ============================================================

total = len(queries)

print("\n")
print("=" * 80)
print("BASELINE RESULTS")
print("=" * 80)

print(f"\nTotal queries: {total}")

print(
    f"\nOverall Recall@1: "
    f"{correct_at_1}/{total} "
    f"= {correct_at_1 / total * 100:.2f}%"
)

print(
    f"Overall Recall@3: "
    f"{correct_at_3}/{total} "
    f"= {correct_at_3 / total * 100:.2f}%"
)

print(
    f"Overall Recall@5: "
    f"{correct_at_5}/{total} "
    f"= {correct_at_5 / total * 100:.2f}%"
)


print("\n" + "-" * 80)
print("HARD QUERIES — ZERO WORD OVERLAP")
print("-" * 80)

print(
    f"\nHard queries: {hard_total}"
)

print(
    f"\nHard Recall@1: "
    f"{hard_correct_at_1}/{hard_total} "
    f"= {hard_correct_at_1 / hard_total * 100:.2f}%"
)

print(
    f"Hard Recall@3: "
    f"{hard_correct_at_3}/{hard_total} "
    f"= {hard_correct_at_3 / hard_total * 100:.2f}%"
)

print(
    f"Hard Recall@5: "
    f"{hard_correct_at_5}/{hard_total} "
    f"= {hard_correct_at_5 / hard_total * 100:.2f}%"
)


# ============================================================
# GAP
# ============================================================

overall = correct_at_1 / total * 100
hard = hard_correct_at_1 / hard_total * 100

print("\n" + "=" * 80)
print("PERFORMANCE GAP")
print("=" * 80)

print(
    f"\nOverall Recall@1 : {overall:.2f}%"
)

print(
    f"Hard Recall@1    : {hard:.2f}%"
)

print(
    f"Gap              : {overall - hard:.2f} percentage points"
)


# ============================================================
# SAVE DETAILED RESULTS
# ============================================================

evaluation_file = BASE_DIR / "data" / "evaluation_results.json"

with open(
    evaluation_file,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        results,
        f,
        indent=2,
        ensure_ascii=False
    )

print(
    f"\nDetailed results saved to:"
    f"\n{evaluation_file}"
)