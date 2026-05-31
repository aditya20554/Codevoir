from app.learning_agent.services.generator import _source_highlights, _source_locked_flashcards


def assert_true(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    source_text = """
    Skip to content Navigation Menu Sign in Pricing Contact sales.
    React components are reusable functions that return UI from props and state.
    State lets a component remember information across renders.
    Effects synchronize a component with external systems such as network APIs or browser subscriptions.
    Keys help React preserve identity when rendering lists.
    Footer Subscribe Privacy Copyright.
    """
    results = [{"text": source_text, "metadata": {"title": "React documentation"}}]

    highlights = _source_highlights(results, "")
    joined_highlights = " ".join(highlights).lower()
    assert_true("navigation menu" not in joined_highlights, "Highlights should filter documentation navigation chrome.")
    assert_true("pricing" not in joined_highlights, "Highlights should filter marketing/page chrome.")
    assert_true("react components" in joined_highlights, "Highlights should retain conceptual source material.")
    assert_true("effects synchronize" in joined_highlights, "Highlights should retain workflow/source concepts.")

    flashcards = _source_locked_flashcards(results, [], "")
    lower_cards = flashcards.lower()
    assert_true(lower_cards.count("q:") >= 4, "Flashcards should produce multiple active-recall questions.")
    assert_true("navigation menu" not in lower_cards, "Flashcards should not include page chrome.")
    assert_true("what is key point" not in lower_cards, "Flashcards should not use generic placeholder questions.")
    assert_true("react component" in lower_cards, "Flashcards should be conceptual and source grounded.")

    print("Learning agent flashcard quality baseline passed")


if __name__ == "__main__":
    main()
