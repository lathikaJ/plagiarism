import pytest
import numpy as np
import ml_engine

def test_cleaning():
    """Test if the text cleaning works as expected."""
    text = "Hello, World! This is a TEST."
    cleaned = ml_engine.clean_text(text)
    assert cleaned == "hello world this is a test"

def test_similarity_identical():
    """Identical texts should have 1.0 similarity."""
    v1 = ml_engine.get_embedding("The quick brown fox.")
    v2 = ml_engine.get_embedding("The quick brown fox.")
    score = ml_engine.calculate_similarity(v1, v2)
    assert score > 0.99

def test_similarity_different():
    """Completely different texts should have low similarity."""
    v1 = ml_engine.get_embedding("The quick brown fox jumps over the lazy dog.")
    v2 = ml_engine.get_embedding("I love eating fresh pizza in the evening.")
    score = ml_engine.calculate_similarity(v1, v2)
    assert score < 0.3

def test_ai_detection_human():
    """Test if human-like text is flagged correctly."""
    text = "Yesterday was a long day. I went to the store, then I walked my dog. It was raining, but I didn't mind."
    prob, status = ml_engine.detect_ai_probability(text)
    assert status == "Likely Human"
    assert prob < 0.5

def test_ai_detection_robotic():
    """Test if repetitive, uniform text is flagged as potential AI."""
    # Extremely uniform sentence length and simple structure
    text = "The cat sits. The dog runs. The bird flies. The fish swims. The sun shines. The moon glows."
    prob, status = ml_engine.detect_ai_probability(text)
    # This should trigger the burstiness heuristic (low variance)
    assert prob > 0.4
