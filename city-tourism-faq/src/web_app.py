

import streamlit as st
import json
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from chatbot import CityTourismFAQChatbot, FAQEntry


@st.cache_resource
def load_chatbot():
    """Load and cache the chatbot instance."""
    faq_path = Path(__file__).parent.parent / "data" / "faq.json"
    return CityTourismFAQChatbot(str(faq_path))


def main():
    st.set_page_config(
        page_title="City Tourism FAQ Chatbot",
        page_icon="🏙️",
        layout="wide"
    )

    # Custom CSS
    st.markdown("""
        <style>
        .stChatMessage { padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; }
        .source-box {
            background-color: #f0f2f6;
            padding: 0.75rem;
            border-radius: 0.5rem;
            margin-top: 0.5rem;
            font-size: 0.85rem;
        }
        .confidence-high { color: #28a745; font-weight: bold; }
        .confidence-medium { color: #ffc107; font-weight: bold; }
        .confidence-low { color: #dc3545; font-weight: bold; }
        .faq-item {
            background-color: #f8f9fa;
            padding: 0.75rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
            border-left: 3px solid #0d6efd;
        }
        .faq-question { font-weight: 600; margin-bottom: 0.25rem; }
        .faq-answer { font-size: 0.9rem; color: #495057; }
        .copy-btn { font-size: 0.75rem; padding: 0.125rem 0.5rem; }
        </style>
    """, unsafe_allow_html=True)

    # Header
    st.title("🏙️ City Tourism FAQ Chatbot")
    st.caption("Semantic Retrieval with Answer Source Attribution")

    # Load chatbot
    with st.spinner("Loading chatbot..."):
        chatbot = load_chatbot()

    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Welcome! I'm your City Tourism FAQ assistant. Ask me about attractions, transportation, dining, tours, or any other city tourism topic."
        })
    if "selected_category" not in st.session_state:
        st.session_state.selected_category = None
    if "show_faq_list" not in st.session_state:
        st.session_state.show_faq_list = False

    # Sidebar with categories
    with st.sidebar:
        st.header("📚 FAQ Categories")
        categories = chatbot.get_all_categories()

        # Category buttons that show FAQs when clicked
        for cat in categories:
            count = len(chatbot.get_faq_by_category(cat))
            is_selected = st.session_state.selected_category == cat

            col1, col2 = st.columns([4, 1])
            with col1:
                if st.button(
                    f"{'▼' if is_selected else '▶'} {cat.title()} ({count})",
                    key=f"cat_{cat}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary"
                ):
                    if is_selected:
                        st.session_state.selected_category = None
                        st.session_state.show_faq_list = False
                    else:
                        st.session_state.selected_category = cat
                        st.session_state.show_faq_list = True
                    st.rerun()
            with col2:
                pass  # Space for alignment

        # Show FAQ list for selected category
        if st.session_state.show_faq_list and st.session_state.selected_category:
            st.divider()
            st.subheader(f"📋 {st.session_state.selected_category.title()} FAQs")
            faqs = chatbot.get_faq_by_category(st.session_state.selected_category)
            for faq in faqs:
                with st.expander(f"❓ {faq.question}"):
                    st.markdown(f"**Answer:** {faq.answer}")
                    st.markdown(f"**Source:** [{faq.source}]({faq.source_url})")
                    # Copy button for the question
                    if st.button("📋 Copy Question", key=f"copy_q_{faq.id}", use_container_width=True):
                        st.code(faq.question, language=None)
                        st.toast("Question displayed above - select and copy!")

        st.divider()
        st.markdown("### ℹ️ About")
        st.markdown("""
        This chatbot uses **sentence embeddings** (all-MiniLM-L6-v2)
        to find the most semantically similar FAQ entry to your question.

        Answers include **source attribution** so you know where the information comes from.
        """)

        st.divider()
        st.markdown("### 💡 Example Questions")
        st.caption("Click any question to send it to the chat")
        examples = [
            "What time does the museum open?",
            "How much is parking in the historic district?",
            "Where can I get free WiFi?",
            "Best restaurants for local food?",
            "When is the best time to visit?"
        ]
        for ex in examples:
            if st.button(ex, key=f"ex_{ex}", use_container_width=True):
                # Add to chat and trigger response
                st.session_state.pending_question = ex
                st.rerun()

    # Handle pending question from example buttons
    if "pending_question" in st.session_state and st.session_state.pending_question:
        prompt = st.session_state.pending_question
        st.session_state.pending_question = None

        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Get bot response
        result = chatbot.get_answer(prompt)

        # Add assistant message
        bot_message = {
            "role": "assistant",
            "content": result["answer"],
            "source": result["source"],
            "source_url": result["source_url"],
            "category": result["category"],
            "matched_question": result["matched_question"],
            "confidence": result["confidence"]
        }
        st.session_state.messages.append(bot_message)
        st.rerun()

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "source" in message and message["source"]:
                st.markdown(f"""
                <div class="source-box">
                <strong>📖 Source:</strong> {message['source']}<br>
                <strong>🔗 URL:</strong> <a href="{message['source_url']}" target="_blank">{message['source_url']}</a><br>
                <strong>📂 Category:</strong> {message['category']}<br>
                <strong>🎯 Matched:</strong> "{message['matched_question']}"<br>
                <strong>📊 Confidence:</strong> <span class="confidence-{get_confidence_class(message['confidence'])}">{message['confidence']:.1%}</span>
                </div>
                """, unsafe_allow_html=True)

    # Chat input
    if prompt := st.chat_input("Ask me about city tourism..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get bot response
        result = chatbot.get_answer(prompt)

        # Add assistant message
        bot_message = {
            "role": "assistant",
            "content": result["answer"],
            "source": result["source"],
            "source_url": result["source_url"],
            "category": result["category"],
            "matched_question": result["matched_question"],
            "confidence": result["confidence"]
        }
        st.session_state.messages.append(bot_message)

        # Display bot response
        with st.chat_message("assistant"):
            st.markdown(result["answer"])
            if result["status"] == "answered":
                st.markdown(f"""
                <div class="source-box">
                <strong>📖 Source:</strong> {result['source']}<br>
                <strong>🔗 URL:</strong> <a href="{result['source_url']}" target="_blank">{result['source_url']}</a><br>
                <strong>📂 Category:</strong> {result['category']}<br>
                <strong>🎯 Matched:</strong> "{result['matched_question']}"<br>
                <strong>📊 Confidence:</strong> <span class="confidence-{get_confidence_class(result['confidence'])}">{result['confidence']:.1%}</span>
                </div>
                """, unsafe_allow_html=True)


def get_confidence_class(confidence: float) -> str:
    """Return CSS class based on confidence level."""
    if confidence >= 0.7:
        return "high"
    elif confidence >= 0.5:
        return "medium"
    else:
        return "low"


if __name__ == "__main__":
    main()