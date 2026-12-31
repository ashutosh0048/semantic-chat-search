# Semantic Chat Search

A semantic search engine for finding relevant messages in a long, messy group conversation.

The system is designed to retrieve messages based on **meaning rather than exact keyword overlap**, while preserving enough conversation context to make the result understandable.

## Features

* Semantic search using multilingual sentence embeddings
* FAISS vector similarity search
* Thread-aware reranking
* Decision-aware retrieval for questions such as "What did we finally decide?"
* Sender-aware retrieval for person-specific questions
* Time-aware retrieval for date/month queries
* Conversation context around the retrieved message
* Hinglish and English mixed-language messages
* Synthetic 6-month group-chat dataset
* Evaluation against 40 queries
* Includes 8 difficult zero-word-overlap queries

## Dataset

The dataset is synthetic and was created specifically for this project.

It contains:

* 5,000 messages
* 8 participants
* Approximately 6 months of conversation
* English + Hinglish
* Typos and informal messages
* Short replies
* Forwarded-style messages
* Media-omitted messages
* Multiple decision-oriented conversation threads

No real private chat data is used.

## Retrieval Approach

The system uses a multi-stage retrieval pipeline:

```text
User Query
    ↓
Multilingual Sentence Embedding
    ↓
FAISS Candidate Retrieval
    ↓
Query-Type Signals
    ├── Semantic meaning
    ├── Sender/person
    ├── Time/month
    └── Decision intent
    ↓
Thread-aware Ranking
    ↓
Relevant Message
    ↓
Surrounding Conversation Context
```

### Why hybrid retrieval?

A single retrieval strategy is not ideal for every type of question.

For example:

**Semantic query**

> When did we decide on the trip?

requires understanding the meaning of the query.

**Person query**

> What did Priya say about the budget?

benefits from sender-aware ranking.

**Time query**

> What did we discuss in August about travelling?

benefits from timestamp-aware retrieval.

**Decision query**

> Which destination did the group eventually settle on?

requires distinguishing the final decision from earlier discussion and proposals.

## Zero-Overlap Evaluation

The benchmark contains 8 deliberately difficult queries where the query and target answer share no words.

Example:

> Which destination did the group eventually settle on?

Target:

> `Rahul: toh Manali final karte hain guys`

The system is therefore tested on semantic understanding rather than simple keyword matching.

## Evaluation

The initial semantic-only baseline achieved:

| Metric          | Baseline |
| --------------- | -------: |
| Recall@1        |     5.0% |
| Recall@3        |    12.5% |
| Recall@5        |    15.0% |
| Hard 8 Recall@1 |       0% |

After adding conversation/thread and decision-aware retrieval:

| Metric          | Improved |
| --------------- | -------: |
| Recall@1        |    22.5% |
| Recall@3        |    35.0% |
| Recall@5        |    40.0% |
| Hard 8 Recall@1 |    37.5% |
| Hard 8 Recall@3 |    37.5% |
| Hard 8 Recall@5 |    37.5% |

The results demonstrate a substantial improvement over the semantic-only baseline, particularly on the difficult zero-overlap queries.

## Running Locally

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

The application will open at:

```text
http://localhost:8501
```

## Example Queries

Try queries such as:

```text
Which destination did the group eventually settle on?
```

```text
Which database solution did everyone settle upon?
```

```text
What did Priya say about the hotel cost?
```

```text
What did we discuss in August about travelling?
```

## Project Structure

```text
semantic-chat-search/
├── app.py
├── data/
├── src/
├── requirements.txt
└── README.md
```

## Limitations

This is a compact retrieval-focused prototype.

The evaluation corpus is synthetic, and the current system can still confuse closely related messages inside a conversation. A production system could improve this using richer temporal reasoning, better conversation segmentation, learned reranking, and larger multilingual embedding models.

## Demo

Pull Request

A short demonstration video shows live semantic queries, including zero-word-overlap examples, and the retrieved message with surrounding conversation context.
