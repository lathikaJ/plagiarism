# Backend Documentation

The backend logic is encapsulated in `ml_engine.py`.

## core Components
### User Interface (ui.py)
A **Streamlit** dashboard that provides:
- Dual-pane text entry for comparison.
- Connection to the FastAPI `/check` endpoint.
- Visual feedback via metrics and color-coded status alerts.

### API Server (app.py)
A **FastAPI** server that exposes the following:
- **`GET /`**: Health check.
- **`POST /check`**: Accepts two strings and returns JSON `{ "score": float, "status": "High/Medium/Low" }`.

### MLEngine Class (ml_engine.py)
The `MLEngine` class manages the lifecycle of the transformer model.

### Key Functions
- `get_embedding(text)`: 
  - Input: Raw string.
  - Output: 384-dimensional numpy vector.
  - Process: Preprocesses the text, then calls `model.encode()`.

- `calculate_similarity(vector1, vector2)`:
  - Input: Two embedding vectors.
  - Output: Float [0, 1] representing semantic similarity.
  - Process: Uses `sklearn.metrics.pairwise.cosine_similarity`.

## Performance Considerations
- The `all-MiniLM-L6-v2` model is chosen for its balance between speed and accuracy.
- Embeddings are computed on the CPU by default but can leverage GPU if available.