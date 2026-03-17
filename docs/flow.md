# Process Flow

The system follows a linear pipeline to detect plagiarism:

1. **Input**: User uploads a source document and a target document.
2. **Preprocessing**:
   - Convert all text to **lowercase**.
   - **Remove punctuation** to ensure semantic focus.
3. **Embedding Generation**: 
   - Pass cleaned text through the `all-MiniLM-L6-v2` model.
   - Retrieve a fixed-size vector representation.
4. **Similarity Calculation**:
   - Compute the cosine angle between the two vectors.
5. **Output**: Display a percentage score and status based on:
   - **High**: >= 0.7 (Likely plagiarism/copying)
   - **Medium**: 0.3 - 0.7 (Moderate overlap/paraphrasing)
   - **Low**: < 0.3 (Original content/low match)