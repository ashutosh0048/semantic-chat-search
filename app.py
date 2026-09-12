import streamlit as st
import sys
from pathlib import Path

# Allow importing from src/
sys.path.append(str(Path(__file__).parent / "src"))

from final_search import search, get_context


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Semantic Chat Search",
    page_icon="💬",
    layout="wide"
)


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------

st.title("💬 Semantic Chat Search")

st.write(
    "Search a 6-month synthetic group conversation using "
    "meaning-aware retrieval."
)

st.caption(
    "5,000 messages • 8 participants • Hinglish + English • "
    "Thread-aware retrieval"
)


# ---------------------------------------------------------
# Search box
# ---------------------------------------------------------

query = st.text_input(
    "Search the conversation",
    placeholder="e.g. Which destination did the group eventually settle on?"
)


search_button = st.button(
    "🔍 Search",
    type="primary"
)


# ---------------------------------------------------------
# Search
# ---------------------------------------------------------

if search_button and query.strip():

    with st.spinner("Searching conversation..."):

        results = search(
            query.strip(),
            k=5
        )


    if not results:

        st.warning("No relevant messages found.")

    else:

        # -------------------------------------------------
        # Best result
        # -------------------------------------------------

        best = results[0]

        st.subheader("Best Match")

        st.markdown(
            f"**{best['sender']}**  \n"
            f"`{best['timestamp']}`"
        )

        st.success(best["text"])

        st.caption(
            f"Message ID: {best['id']} • "
            f"Thread: {best['thread_id']} • "
            f"Semantic score: {best['semantic']:.3f}"
        )


        # -------------------------------------------------
        # Conversation context
        # -------------------------------------------------

        st.subheader("Conversation Context")

        context = get_context(
            best,
            window=3
        )

        for message in context:

            if message["id"] == best["id"]:

                st.markdown(
                    f"**👉 {message['sender']}** "
                    f"`{message['timestamp']}`"
                )

                st.info(message["text"])

            else:

                st.markdown(
                    f"**{message['sender']}** "
                    f"`{message['timestamp']}`"
                )

                st.write(message["text"])


        # -------------------------------------------------
        # Other results
        # -------------------------------------------------

        st.subheader("Other Relevant Messages")

        for i, result in enumerate(
            results[1:],
            start=2
        ):

            with st.expander(
                f"#{i} — {result['sender']}: "
                f"{result['text']}"
            ):

                st.write(
                    f"**Message ID:** {result['id']}"
                )

                st.write(
                    f"**Timestamp:** {result['timestamp']}"
                )

                st.write(
                    f"**Thread:** {result['thread_id']}"
                )

                st.write(
                    f"**Semantic score:** "
                    f"{result['semantic']:.3f}"
                )


# ---------------------------------------------------------
# Example queries
# ---------------------------------------------------------

with st.sidebar:

    st.header("Example Queries")

    st.write("Try:")

    st.code(
        "Which destination did the group eventually settle on?"
    )

    st.code(
        "Which database solution did everyone settle upon?"
    )

    st.code(
        "What did Priya say about the hotel cost?"
    )

    st.code(
        "What did we discuss in August about travelling?"
    )

    st.divider()

    st.write("Dataset")

    st.write("• 5,000 messages")
    st.write("• 8 participants")
    st.write("• 6 months")
    st.write("• Hinglish + English")
    st.write("• Synthetic group chat")