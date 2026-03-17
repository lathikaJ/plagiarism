# Product Requirements Document (PRD) - Plagiarism Detection System

## 1. Overview
A high-performance system for detecting plagiarism using semantic understanding (Machine Learning) rather than simple keyword matching. It also identifies the likelihood of content being AI-generated.

## 2. Core Features
- **Semantic Similarity**: Using `SentenceTransformers` to find paraphrased content.
- **AI Detection**: Heuristic-based analysis of sentence variance and complexity.
- **Real-time API**: A FastAPI backend for seamless integration.
- **Dashboard**: A Streamlit frontend for non-technical users.

## 3. Technical Constraints
- **Model**: `all-MiniLM-L6-v2` for the best performance/accuracy tradeoff.
- **Frameworks**: Python, FastAPI, Streamlit, PyTorch, NLTK.
- **Deployment**: Virtual environment based setup.

## 4. Success Metrics
- **Similarity Thresholds**: 
  - < 0.35: Low/Original
  - 0.35 - 0.7: Medium/Review Required
  - \> 0.7: High/Likely Plagiarized
- **AI Triage**: Must flag texts with uniform length and low diversity.