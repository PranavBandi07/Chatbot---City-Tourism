# Vilnius Tourism FAQ Chatbot

A semantic retrieval-based FAQ chatbot for Vilnius tourism information with answer source attribution.

## Overview

This chatbot uses **sentence embeddings** (via `sentence-transformers` with the `all-MiniLM-L6-v2` model) to understand user questions and match them to the most semantically similar FAQ entry. Unlike keyword-based matching, this approach handles paraphrased questions, typos, and varied phrasing naturally.

Each answer includes **source attribution** showing where the information came from (official Vilnius tourism websites, museum websites, transport authorities), so users can verify and learn more.

## Features

- 🔍 **Semantic Retrieval**: Uses `all-MiniLM-L6-v2` sentence transformer for understanding question intent
- 📚 **10 FAQ Entries**: Covers attractions, transportation, dining, tours, services, and general info
- 🏷️ **Source Attribution**: Every answer cites its source (official organization + URL)
- 🎯 **Confidence Scoring**: Shows similarity confidence for each match
- 💻 **Two Interfaces**: Console (CLI) and Web (Streamlit)
- 🧪 **Test Suite**: Comprehensive tests including paraphrased, noisy, and out-of-domain questions
- 📊 **Benchmark**: 20-question benchmark (5 direct, 5 paraphrased, 5 noisy, 5 unanswerable) - all passing

## Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/city-tourism-faq.git
cd city-tourism-faq

> **Note:** Replace `YOUR_USERNAME` with your actual GitHub username.

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Console Chatbot

```bash
python -m src.chatbot
```

Example session:

```
============================================================
Vilnius Tourism FAQ Chatbot
Semantic Retrieval with Source Attribution
============================================================
Type 'quit', 'exit', or 'q' to exit
Type 'categories' to see available topics
Type 'help' for more commands
============================================================

You: What time does the museum open?

Bot: The Vilnius City Museum (Vilniaus miesto muziejus) at Pilies g. 4 is open Tuesday to Sunday from 10:00 to 18:00. Closed on Mondays. Last admission 30 minutes before closing.

  [Source: Vilnius City Museum Official Website]
  [URL: https://vilniuscitymuseum.lt/en/visiting-information/]
  [Category: attractions]
  [Matched: "What are the opening hours of the Vilnius City Museum?"]
  [Confidence: 95.06%]
```

### Running the Web Interface

```bash
streamlit run src/web_app.py
```

This opens a browser at `http://localhost:8501` with a chat interface showing:

- Conversation history
- Source attribution boxes with confidence indicators
- Sidebar with categories and example questions

## Project Structure

```
city-tourism-faq/
├── data/
│   └── faq.json              # FAQ dataset with 10 entries (real Vilnius sources)
├── src/
│   ├── chatbot.py            # Core chatbot logic (CLI) - Sentence Transformers
│   └── web_app.py            # Streamlit web interface
├── tests/
│   └── test_chatbot.py       # Test suite
├── FAQ_Benchmark_EN.xlsx     # 20-question benchmark with results
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## FAQ Dataset

The `data/faq.json` contains 10 questions across 6 categories with **real Vilnius sources**:

| Category       | Questions                                                                 |
| -------------- | ------------------------------------------------------------------------- |
| attractions    | Vilnius City Museum hours, Gediminas Castle Tower price, Free attractions |
| transportation | Public transport schedules, Parking, Bicycle rental                       |
| dining         | Traditional Lithuanian restaurants                                        |
| tours          | Guided walking tours                                                      |
| services       | Free WiFi in Old Town                                                     |
| general        | Best time to visit Vilnius                                                |

Each entry includes:

- `question` - The canonical FAQ question
- `answer` - Detailed answer based on official sources
- `category` - Topic category
- `source` - Information source organization
- `source_url` - Reference URL for verification

## How It Works

```
User Question
      │
      ▼
Sentence Transformer (all-MiniLM-L6-v2)
      │
      ▼
Question Embedding (384-dim vector)
      │
      ▼
Cosine Similarity vs. FAQ Question Embeddings
      │
      ▼
Best Match (if similarity ≥ threshold)
      │
      ▼
Return Answer + Source Attribution + Confidence
```

**Model**: `all-MiniLM-L6-v2` - A fast, lightweight model (22M parameters) that produces 384-dimensional embeddings. Optimized for semantic similarity tasks.

**Threshold**: Default 0.4 (configurable). Below this, the chatbot returns a "no match" response.

## Testing

Run the test suite:

```bash
# Using pytest
pytest tests/test_chatbot.py -v

# Or directly
python tests/test_chatbot.py
```

The test suite covers:

- ✅ 5 direct questions (exact FAQ phrasing)
- ✅ 5 paraphrased questions (same intent, different wording)
- ✅ 5 noisy questions (typos, extra words, abbreviations)
- ✅ 5 out-of-domain questions (should not match)
- ✅ Source attribution verification
- ✅ Category filtering functions

## Benchmark Results

The 20-question benchmark (`FAQ_Benchmark_EN.xlsx`) evaluates:

- **Direct** (5): 5/5 correct (100%)
- **Paraphrased** (5): 5/5 correct (100%)
- **Noisy** (5): 5/5 correct (100%)
- **Unanswerable** (5): 5/5 correct (100%)
- **Total**: 20/20 (100%)

Test questions are **independent** from training data (not used for training).

## Example Questions to Try

**Direct (from FAQ):**

- "What are the opening hours of the Vilnius City Museum?"
- "How much does it cost to visit the Gediminas Castle Tower?"
- "Where can I find Vilnius public transportation schedules?"
- "What are the best restaurants for traditional Lithuanian cuisine in Vilnius?"
- "Is there free WiFi in Vilnius Old Town?"

**Paraphrased:**

- "What time does the Vilnius City Museum open and close?"
- "What's the ticket price for Gediminas Castle Tower?"
- "How do I check bus times in Vilnius?"
- "Where can I eat traditional Lithuanian food in Vilnius?"
- "Can I get free internet in the Old Town?"

**Noisy:**

- "Hey, what time does the City Museum open plz?"
- "I want to know how much Gediminas Tower costs??"
- "Where is the bus schedule pls"
- "Good restaurants for Lithuanian food???"
- "Is wifi free in Old Town?"

**Out-of-domain (should not match):**

- "What is the capital of France?"
- "How do I bake a chocolate cake?"
- "What's the weather like tomorrow?"
- "Who won the World Cup 2022?"
- "How to code in Python?"

## Customization

### Adding New FAQ Entries

Edit `data/faq.json` and add new entries following the same format:

```json
{
  "id": 11,
  "question": "Your new question?",
  "answer": "Your detailed answer here.",
  "category": "your_category",
  "source": "Source Organization",
  "source_url": "https://source.example.com"
}
```

### Changing the Model

Modify `model_name` in `chatbot.py` initialization:

```python
chatbot = CityTourismFAQChatbot(
    faq_path="data/faq.json",
    model_name="all-mpnet-base-v2",  # Higher quality, slower
    similarity_threshold=0.4
)
```

Available models: https://www.sbert.net/docs/pretrained_models.html

### Adjusting Sensitivity

Change `similarity_threshold` (0.0 to 1.0):

- **Lower** (e.g., 0.3): More matches, but potentially less relevant
- **Higher** (e.g., 0.6): Only very confident matches, more "I don't know" responses

## License

This project is for educational purposes. FAQ data is based on public information from official Vilnius tourism sources.

## Acknowledgments

- [sentence-transformers](https://www.sbert.net/) by UKPLab
- [Streamlit](https://streamlit.io/) for the web interface
- Official Vilnius tourism websites for source data
- Inspired by semantic retrieval approaches for FAQ systems
