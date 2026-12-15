import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    print("Required packages not found. Install with:")
    print("pip install sentence-transformers scikit-learn")
    raise


@dataclass
class FAQEntry:
    """Represents a single FAQ entry with metadata."""
    id: int
    question: str
    answer: str
    category: str
    source: str
    source_url: str
    embedding: Optional[np.ndarray] = None


class CityTourismFAQChatbot:
    """
    Semantic retrieval-based FAQ chatbot for city tourism.

    Uses sentence-transformers to embed questions and find the most similar
    FAQ entry using cosine similarity. Returns answer with source attribution.
    """

    def __init__(
        self,
        faq_path: str,
        model_name: str = "all-MiniLM-L6-v2",
        similarity_threshold: float = 0.4
    ):
        """
        Initialize the chatbot.

        Args:
            faq_path: Path to the FAQ JSON file
            model_name: Sentence transformer model to use
            similarity_threshold: Minimum similarity score to consider a match
        """
        self.faq_path = Path(faq_path)
        self.model_name = model_name
        self.similarity_threshold = similarity_threshold
        self.model = None
        self.faq_entries: List[FAQEntry] = []
        self.question_embeddings: Optional[np.ndarray] = None

        self._load_model()
        self._load_faq()
        self._compute_embeddings()

    def _load_model(self):
        """Load the sentence transformer model."""
        print(f"Loading model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name)
        print("Model loaded successfully.")

    def _load_faq(self):
        """Load FAQ entries from JSON file."""
        with open(self.faq_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.faq_entries = [
            FAQEntry(
                id=item['id'],
                question=item['question'],
                answer=item['answer'],
                category=item['category'],
                source=item['source'],
                source_url=item['source_url']
            )
            for item in data['faq']
        ]
        print(f"Loaded {len(self.faq_entries)} FAQ entries.")

    def _compute_embeddings(self):
        """Compute embeddings for all FAQ questions."""
        questions = [entry.question for entry in self.faq_entries]
        print("Computing embeddings for FAQ questions...")
        self.question_embeddings = self.model.encode(questions, convert_to_numpy=True)

        # Store embeddings in FAQ entries for reference
        for i, entry in enumerate(self.faq_entries):
            entry.embedding = self.question_embeddings[i]

        print("Embeddings computed.")

    def find_best_match(self, user_question: str) -> Tuple[Optional[FAQEntry], float]:
        """
        Find the most semantically similar FAQ entry.

        Args:
            user_question: The user's input question

        Returns:
            Tuple of (best matching FAQEntry, similarity_score) or (None, 0.0) if no match
        """
        # Encode user question
        user_embedding = self.model.encode([user_question], convert_to_numpy=True)

        # Compute cosine similarities
        similarities = cosine_similarity(user_embedding, self.question_embeddings)[0]

        # Find best match
        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]

        if best_score >= self.similarity_threshold:
            return self.faq_entries[best_idx], float(best_score)
        else:
            return None, float(best_score)

    def get_answer(self, user_question: str) -> Dict:
        """
        Get answer for a user question with source attribution.

        Args:
            user_question: The user's input question

        Returns:
            Dictionary with answer, source info, and confidence
        """
        match, confidence = self.find_best_match(user_question)

        if match:
            return {
                "answer": match.answer,
                "source": match.source,
                "source_url": match.source_url,
                "category": match.category,
                "matched_question": match.question,
                "confidence": round(confidence, 4),
                "status": "answered"
            }
        else:
            return {
                "answer": "I'm sorry, I don't have information about that. Please try rephrasing your question or ask about something else related to city tourism.",
                "source": None,
                "source_url": None,
                "category": None,
                "matched_question": None,
                "confidence": round(confidence, 4),
                "status": "no_match"
            }

    def get_all_categories(self) -> List[str]:
        """Get list of all FAQ categories."""
        return sorted(list(set(entry.category for entry in self.faq_entries)))

    def get_faq_by_category(self, category: str) -> List[FAQEntry]:
        """Get all FAQ entries for a specific category."""
        return [entry for entry in self.faq_entries if entry.category == category]


def run_console_chatbot():
    """Run the chatbot in console mode."""
    faq_path = Path(__file__).parent.parent / "data" / "faq.json"

    print("=" * 60)
    print("City Tourism FAQ Chatbot")
    print("Semantic Retrieval with Source Attribution")
    print("=" * 60)
    print("Type 'quit', 'exit', or 'q' to exit")
    print("Type 'categories' to see available topics")
    print("Type 'help' for more commands")
    print("=" * 60)

    chatbot = CityTourismFAQChatbot(str(faq_path))

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if user_input.lower() in ('quit', 'exit', 'q'):
                print("\nThank you for using City Tourism FAQ Chatbot. Have a great trip!")
                break

            if user_input.lower() == 'help':
                print("\nCommands:")
                print("  quit/exit/q - Exit the chatbot")
                print("  categories - Show all FAQ categories")
                print("  help - Show this help message")
                continue

            if user_input.lower() == 'categories':
                categories = chatbot.get_all_categories()
                print("\nAvailable categories:")
                for cat in categories:
                    count = len(chatbot.get_faq_by_category(cat))
                    print(f"  {cat} ({count} questions)")
                continue

            if not user_input:
                continue

            result = chatbot.get_answer(user_input)

            print(f"\nBot: {result['answer']}")

            if result['status'] == 'answered':
                print(f"\n  [Source: {result['source']}]")
                print(f"  [URL: {result['source_url']}]")
                print(f"  [Category: {result['category']}]")
                print(f"  [Matched: \"{result['matched_question']}\"]")
                print(f"  [Confidence: {result['confidence']:.2%}]")
            else:
                print(f"\n  [Confidence: {result['confidence']:.2%} - Below threshold]")

        except KeyboardInterrupt:
            print("\n\nExiting... Goodbye!")
            break
        except EOFError:
            break


if __name__ == "__main__":
    run_console_chatbot()