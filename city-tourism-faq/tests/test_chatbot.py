"""
Test script for City Tourism FAQ Chatbot (Sentence Transformers Version).

Run with: python -m pytest tests/test_chatbot.py -v
Or directly: python tests/test_chatbot.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from chatbot import CityTourismFAQChatbot


def test_chatbot():
    """Run comprehensive tests on the chatbot."""
    faq_path = Path(__file__).parent.parent / "data" / "faq.json"

    print("=" * 60)
    print("Testing City Tourism FAQ Chatbot (Sentence Transformers)")
    print("=" * 60)

    # Initialize chatbot
    chatbot = CityTourismFAQChatbot(str(faq_path), similarity_threshold=0.4)

    # Test cases: (user_question, expected_category, description)
    # These are INDEPENDENT test questions NOT in the training data
    test_cases = [
        # Direct questions (match the exact FAQ phrasing)
        ("What are the opening hours of the Vilnius City Museum?", "attractions", "Direct question - museum hours"),
        ("How much does it cost to visit the Gediminas Castle Tower?", "attractions", "Direct question - castle tower price"),
        ("Where can I find Vilnius public transportation schedules?", "transportation", "Direct question - transit schedules"),
        ("What are the best restaurants for traditional Lithuanian cuisine in Vilnius?", "dining", "Direct question - restaurants"),
        ("Is there free WiFi in Vilnius Old Town?", "services", "Direct question - free WiFi"),

        # Paraphrased questions (same intent, different wording)
        ("What time does the Vilnius City Museum open and close?", "attractions", "Paraphrased - museum hours"),
        ("What's the ticket price for Gediminas Castle Tower?", "attractions", "Paraphrased - castle tower price"),
        ("How do I check bus times in Vilnius?", "transportation", "Paraphrased - transit schedules"),
        ("Where can I eat traditional Lithuanian food in Vilnius?", "dining", "Paraphrased - restaurants"),
        ("Can I get free internet in the Old Town?", "services", "Paraphrased - free WiFi"),

        # Noisy questions (typos, extra words, abbreviations)
        ("Hey, what time does the City Museum open plz?", "attractions", "Noisy - museum hours with typo"),
        ("I want to know how much Gediminas Tower costs??", "attractions", "Noisy - tower price with extra words"),
        ("Where is the bus schedule pls", "transportation", "Noisy - transit with abbreviation"),
        ("Good restaurants for Lithuanian food???", "dining", "Noisy - restaurants with punctuation"),
        ("Is wifi free in Old Town?", "services", "Noisy - lowercase wifi"),

        # Out-of-domain questions (should not match well)
        ("What is the capital of France?", None, "Out-of-domain - geography"),
        ("How do I bake a chocolate cake?", None, "Out-of-domain - cooking"),
        ("What's the weather like tomorrow?", None, "Out-of-domain - weather"),
        ("Who won the World Cup 2022?", None, "Out-of-domain - sports"),
        ("How to code in Python?", None, "Out-of-domain - programming"),
    ]

    print("\nRunning test cases...\n")
    print(f"{'#':<3} {'Status':<10} {'Confidence':<12} {'Category':<15} {'Question'}")
    print("-" * 100)

    passed = 0
    failed = 0

    for i, (question, expected_cat, description) in enumerate(test_cases, 1):
        result = chatbot.get_answer(question)
        confidence = result['confidence']
        matched_cat = result['category']
        status = result['status']

        # Determine if test passed
        if expected_cat is None:
            # Out-of-domain: should be no_match or low confidence
            test_passed = status == "no_match" or confidence < 0.4
        else:
            # In-domain: should match correct category with good confidence
            test_passed = status == "answered" and matched_cat == expected_cat and confidence >= 0.4

        status_str = "✅ PASS" if test_passed else "❌ FAIL"
        if test_passed:
            passed += 1
        else:
            failed += 1

        conf_str = f"{confidence:.2%}"
        cat_str = matched_cat if matched_cat else "N/A"
        q_short = question[:50] + "..." if len(question) > 50 else question

        print(f"{i:<3} {status_str:<10} {conf_str:<12} {cat_str:<15} {q_short}")

    print("-" * 100)
    print(f"\nResults: {passed} passed, {failed} failed out of {len(test_cases)} tests")

    # Test source attribution
    print("\n" + "=" * 60)
    print("Testing Source Attribution")
    print("=" * 60)

    result = chatbot.get_answer("What are the opening hours of the Vilnius City Museum?")
    assert result['status'] == "answered"
    assert result['source'] == "Vilnius City Museum Official Website"
    assert "vilniuscitymuseum.lt" in result['source_url']
    assert result['category'] == "attractions"
    print("✅ Source attribution works correctly")
    print(f"   Source: {result['source']}")
    print(f"   URL: {result['source_url']}")
    print(f"   Category: {result['category']}")
    print(f"   Matched Question: {result['matched_question']}")

    # Test categories
    print("\n" + "=" * 60)
    print("Testing Category Functions")
    print("=" * 60)

    categories = chatbot.get_all_categories()
    print(f"✅ Categories: {categories}")

    for cat in categories:
        entries = chatbot.get_faq_by_category(cat)
        print(f"   {cat}: {len(entries)} entries")

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = test_chatbot()
    sys.exit(0 if success else 1)