import json
import re
from pathlib import Path


CHAT_FILE = Path("data/chat.jsonl")
QUERY_FILE = Path("data/queries.json")


def tokenize(text):
    """
    Convert text into lowercase word tokens.

    This is deliberately simple because we want to verify
    lexical overlap, not perform sophisticated NLP here.
    """
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


# ============================================================
# LOAD CHAT
# ============================================================

with open(CHAT_FILE, "r", encoding="utf-8") as f:
    messages = [json.loads(line) for line in f]


# ============================================================
# HELPER
# ============================================================

def find_message(thread_id, exact_text):
    """
    Find a message inside a known decision thread.
    """

    for message in messages:
        if (
            message["thread_id"] == thread_id
            and message["text"].lower() == exact_text.lower()
        ):
            return message

    raise ValueError(
        f"Could not find message: {thread_id} -> {exact_text}"
    )


def find_any_message(thread_id, contains_text):
    """
    Find a message in a thread containing a phrase.
    """

    for message in messages:
        if (
            message["thread_id"] == thread_id
            and contains_text.lower() in message["text"].lower()
        ):
            return message

    raise ValueError(
        f"Could not find message containing: {contains_text}"
    )


# ============================================================
# GOLD ANSWERS
# ============================================================

trip_decision = find_message(
    "trip_decision",
    "toh Manali final karte hain guys"
)

trip_dates = find_message(
    "trip_decision",
    "18-22 sabke liye chalega?"
)

trip_budget = find_message(
    "trip_decision",
    "around 1800 per night"
)

database_decision = find_message(
    "database_decision",
    "Postgres rakhte hain"
)

database_reason = find_message(
    "database_decision",
    "data kaafi relational hai"
)

event_decision = find_message(
    "event_decision",
    "toh Blue Door final?"
)

event_price = find_message(
    "event_decision",
    "around 900 per person"
)

event_time = find_message(
    "event_decision",
    "Saturday 7 PM"
)


# ============================================================
# 40 EVALUATION QUERIES
# ============================================================
#
# 8 HARD QUERIES:
# The query shares ZERO WORDS with its gold answer.
#
# 32 NORMAL QUERIES:
# Semantic / person / time queries.
# ============================================================

queries = [

    # --------------------------------------------------------
    # HARD 1
    # --------------------------------------------------------

    {
        "query_id": 1,
        "query": "Which destination did the group eventually settle on?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 2
    # --------------------------------------------------------

    {
        "query_id": 2,
        "query": "Where were they ultimately going to travel?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 3
    # --------------------------------------------------------

    {
        "query_id": 3,
        "query": "What location was finally selected for the getaway?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 4
    # --------------------------------------------------------

    {
        "query_id": 4,
        "query": "Which database solution did everyone settle upon?",
        "answer_id": database_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 5
    # --------------------------------------------------------

    {
        "query_id": 5,
        "query": "What storage technology was ultimately chosen?",
        "answer_id": database_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 6
    # --------------------------------------------------------

    {
        "query_id": 6,
        "query": "Which venue was ultimately selected for the celebration?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 7
    # --------------------------------------------------------

    {
        "query_id": 7,
        "query": "Where would the birthday gathering take place?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # --------------------------------------------------------
    # HARD 8
    # --------------------------------------------------------

    {
        "query_id": 8,
        "query": "What place did they finally choose for the party?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": True
    },

    # ========================================================
    # NORMAL SEMANTIC QUERIES
    # ========================================================

    {
        "query_id": 9,
        "query": "When did everyone agree about the trip destination?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 10,
        "query": "When was the travel plan finalized?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 11,
        "query": "Which place were people considering for their vacation?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 12,
        "query": "What did the group settle on for the trip?",
        "answer_id": trip_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 13,
        "query": "What was the agreed database choice?",
        "answer_id": database_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 14,
        "query": "Which option did they choose for storing the project data?",
        "answer_id": database_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 15,
        "query": "What database did the team finally agree to use?",
        "answer_id": database_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 16,
        "query": "What was selected for the birthday celebration?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 17,
        "query": "Where did the birthday group decide to meet?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 18,
        "query": "What restaurant or cafe was chosen for the celebration?",
        "answer_id": event_decision["id"],
        "type": "semantic",
        "hard": False
    },

    # ========================================================
    # PERSON QUERIES
    # ========================================================

    {
        "query_id": 19,
        "query": "What did Priya say about the hotel cost?",
        "answer_id": trip_budget["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 20,
        "query": "How much did Priya mention for accommodation?",
        "answer_id": trip_budget["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 21,
        "query": "What was Priya's comment about the nightly price?",
        "answer_id": trip_budget["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 22,
        "query": "What did Priya say about the database decision?",
        "answer_id": database_decision["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 23,
        "query": "Which database did Priya recommend?",
        "answer_id": database_decision["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 24,
        "query": "What did Priya think about the data structure?",
        "answer_id": database_reason["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 25,
        "query": "What did Priya say about the birthday venue?",
        "answer_id": event_decision["id"],
        "type": "person",
        "hard": False
    },

    {
        "query_id": 26,
        "query": "What place did Priya suggest for the celebration?",
        "answer_id": event_decision["id"],
        "type": "person",
        "hard": False
    },

    # ========================================================
    # TIME QUERIES
    # ========================================================

    {
        "query_id": 27,
        "query": "What was discussed during the March database conversation?",
        "answer_id": database_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 28,
        "query": "What decision was made in March?",
        "answer_id": database_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 29,
        "query": "What did the group discuss around the middle of March?",
        "answer_id": database_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 30,
        "query": "What happened in the May birthday discussion?",
        "answer_id": event_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 31,
        "query": "What was decided during the May conversation?",
        "answer_id": event_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 32,
        "query": "What did they discuss in August about travelling?",
        "answer_id": trip_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 33,
        "query": "What decision appeared in the August chat?",
        "answer_id": trip_decision["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 34,
        "query": "What was being planned during the August trip conversation?",
        "answer_id": trip_decision["id"],
        "type": "time",
        "hard": False
    },

    # ========================================================
    # MORE MIXED QUERIES
    # ========================================================

    {
        "query_id": 35,
        "query": "What dates did everyone discuss for the holiday?",
        "answer_id": trip_dates["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 36,
        "query": "What travel dates were proposed for the group?",
        "answer_id": trip_dates["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 37,
        "query": "How much would the accommodation cost per night?",
        "answer_id": trip_budget["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 38,
        "query": "How expensive was the birthday plan expected to be?",
        "answer_id": event_price["id"],
        "type": "semantic",
        "hard": False
    },

    {
        "query_id": 39,
        "query": "What time was the birthday meetup planned for?",
        "answer_id": event_time["id"],
        "type": "time",
        "hard": False
    },

    {
        "query_id": 40,
        "query": "What evening timing did they settle on for the celebration?",
        "answer_id": event_time["id"],
        "type": "time",
        "hard": False
    },
]


# ============================================================
# VERIFY HARD QUERIES
# ============================================================

print("\nVERIFYING HARD QUERIES")
print("=" * 70)

hard_count = 0

for query in queries:

    if not query["hard"]:
        continue

    hard_count += 1

    answer = next(
        m for m in messages
        if m["id"] == query["answer_id"]
    )

    query_words = tokenize(query["query"])
    answer_words = tokenize(answer["text"])

    overlap = query_words & answer_words

    print(f"\nQuery {query['query_id']}:")
    print(f"  Query : {query['query']}")
    print(f"  Answer: {answer['sender']}: {answer['text']}")
    print(f"  ID    : {answer['id']}")
    print(f"  Overlap: {overlap}")

    if overlap:
        raise ValueError(
            f"Hard query {query['query_id']} has lexical overlap: {overlap}"
        )


print("\n" + "=" * 70)
print(f"Hard queries verified: {hard_count}/8")
print("=" * 70)


# ============================================================
# SAVE
# ============================================================

with open(QUERY_FILE, "w", encoding="utf-8") as f:
    json.dump(queries, f, indent=2, ensure_ascii=False)


print(f"\nSaved {len(queries)} queries to {QUERY_FILE}")