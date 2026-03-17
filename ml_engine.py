import nltk
import string
import numpy as np
import logging
import sys
import os
from typing import List, Tuple, Any, Optional

# Ensure we can find the heavy libraries
try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    # If not installed, we'll log it clearly at runtime
    pass

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MLEngine")

class MLEngine:
    """
    Core ML Logic for Plagiarism and AI Detection.
    Uses a Singleton pattern to manage the heavy Transformer model.
    """
    _instance: Optional['MLEngine'] = None
    _model: Any = None

    def __new__(cls) -> 'MLEngine':
        if cls._instance is None:
            cls._instance = super(MLEngine, cls).__new__(cls)
            # Ensure NLTK data is present
            cls._setup_nltk()
        return cls._instance

    @staticmethod
    def _setup_nltk():
        """Downloads required NLTK resources if missing."""
        resources = ['punkt', 'punkt_tab', 'stopwords']
        for res in resources:
            try:
                nltk.download(res, quiet=True)
            except Exception as e:
                logger.warning(f"NLTK resource '{res}' download failed: {e}")

    @property
    def model(self) -> Any:
        """Lazy loader for the SentenceTransformer model."""
        if self._model is None:
            try:
                logger.info("Initializing SentenceTransformer: all-MiniLM-L6-v2")
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                logger.error(f"Failed to load Transformer model: {e}")
                # Fallback or re-raise
                raise
        return self._model

    def clean_text(self, text: str) -> str:
        """Removes punctuation and normalizes case."""
        if not text:
            return ""
        text = str(text).lower()
        table = str.maketrans('', '', string.punctuation)
        return text.translate(table)

    def get_embedding(self, text: str) -> np.ndarray:
        """Generates a 384-dimensional vector for a block of text."""
        cleaned = self.clean_text(text)
        return self.model.encode(cleaned)

    def calculate_similarity(self, vector1: np.ndarray, vector2: np.ndarray) -> float:
        """Computes Cosine Similarity between two text vectors."""
        v1 = np.asanyarray(vector1).reshape(1, -1)
        v2 = np.asanyarray(vector2).reshape(1, -1)
        score = cosine_similarity(v1, v2)[0][0]
        return float(np.clip(score, 0.0, 1.0))

    def detect_ai_probability(self, text: str) -> Tuple[float, str]:
        """
        Calculates AI Likelihood using Burstiness and Diversity heuristics.
        - High Burstiness (High Variance in sentence length) -> Likely Human.
        - Low Diversity (High repetition) -> Likely AI.
        """
        try:
            sentences = nltk.sent_tokenize(text)
        except Exception:
            return 0.5, "Error: Tokenization failed"

        if len(sentences) < 2:
            return 0.4, "Too short for AI analysis"

        # 1. Burstiness (Sentence Length Variance)
        # AI often produces sentences of very similar lengths.
        sentence_lengths = [len(nltk.word_tokenize(s)) for s in sentences]
        variance = np.var(sentence_lengths)
        # Convert variance to a score in [0, 1] - where 1 means zero variance (AI trait)
        burstiness_score = 1.0 / (1.0 + np.sqrt(variance))

        # 2. Word Diversity (TTR)
        # AI often uses a more restricted/common vocabulary set.
        words = nltk.word_tokenize(self.clean_text(text))
        if not words:
            return 0.0, "Empty Input"
        
        unique_words = set(words)
        ttr = len(unique_words) / len(words)
        diversity_score = 1.0 - ttr

        # Final Weighted Heuristic
        ai_score = (burstiness_score * 0.7) + (diversity_score * 0.3)
        ai_score = float(np.clip(ai_score, 0.0, 1.0))

        # Status Mapping
        if ai_score >= 0.70:
            status = "Highly Likely AI"
        elif ai_score >= 0.40:
            status = "Possible AI"
        else:
            status = "Likely Human"
            
        return ai_score, status

    def analyze_sentences(self, reference_text: str, suspicious_text: str) -> List[dict]:
        """
        Analyzes each sentence in the suspicious text for similarity against the reference.
        Returns a list of dicts with 'text' and 'score'.
        """
        try:
            sus_sentences = nltk.sent_tokenize(suspicious_text)
        except Exception:
            return [{"text": suspicious_text, "score": 0.0}]

        if not sus_sentences:
            return []

        # Get embedding for the whole reference text for efficient comparison
        ref_embedding = self.get_embedding(reference_text)
        
        analysis = []
        for sentence in sus_sentences:
            if len(sentence.strip()) < 10: # Skip very short snippets
                analysis.append({"text": sentence, "score": 0.0})
                continue
                
            sent_embedding = self.get_embedding(sentence)
            score = self.calculate_similarity(ref_embedding, sent_embedding)
            analysis.append({"text": sentence, "score": score})
            
        return analysis

# Global singleton instance
_engine_instance = MLEngine()

# --- Public API ---
def get_embedding(text: str):
    return _engine_instance.get_embedding(text)

def clean_text(text: str):
    return _engine_instance.clean_text(text)

def calculate_similarity(v1: Any, v2: Any):
    return _engine_instance.calculate_similarity(v1, v2)

def detect_ai_probability(text: str):
    return _engine_instance.detect_ai_probability(text)

def analyze_sentences(reference: str, suspicious: str):
    return _engine_instance.analyze_sentences(reference, suspicious)
