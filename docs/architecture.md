# System Architecture

The Plagiarism Detection system is built with a modular architecture consisting of the following layers:

## 1. Frontend Layer (Streamlit)
- Handles user document uploads.
- Displays similarity scores and highlighted matches.
- Provides a clean, interactive dashboard.

## 2. ML Engine (Backend Core)
- **Model**: `all-MiniLM-L6-v2` via `sentence-transformers`.
- **Logic**: Converts raw text into high-dimensional semantic vectors (embeddings).
- **Comparison**: Uses Cosine Similarity to determine how closely two vectors related in semantic space.

## 3. Preprocessing Pipeline
- Normalization (lowercasing).
- Noise reduction (punctuation removal using NLTK).