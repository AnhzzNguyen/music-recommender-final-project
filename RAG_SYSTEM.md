# Retrieval-Augmented Generation (RAG) System for Music Recommender

## Overview

This document describes how Retrieval-Augmented Generation (RAG) can be integrated into the Music Recommender system. RAG combines information retrieval with AI generation to provide more accurate and contextual recommendations.

## System Architecture Diagram

```mermaid
graph TB
    subgraph "User Input"
        UI["👤 User Query<br/>e.g., 'Music like <br/>synthwave but relaxing'"]
    end

    subgraph "Retrieval Component"
        QUERY_ENCODE["Query Encoder<br/>Convert text → vector"]
        RETRIEVER["🔍 Retriever<br/>Search songs.csv<br/>Find K similar songs"]
        KNOWLEDGE["📚 Knowledge Base<br/>- songs.csv<br/>- Song embeddings<br/>- Genre/Mood mappings"]
    end

    subgraph "Agent Processing"
        AGENT["🤖 LLM Agent<br/>Read retrieved context<br/>Understand user intent"]
        CONTEXT["📋 Augmented Context<br/>Retrieved songs +<br/>User preferences +<br/>Metadata"]
    end

    subgraph "Recommendation Engine"
        SCORE["score_song()<br/>Distance-based scoring"]
        RANK["recommend_songs()<br/>Sort & rank top-K"]
    end

    subgraph "Human Evaluation"
        EXPLAIN["✨ Explanation Generator<br/>Why was this recommended?"]
        HUMAN_CHECK["👨‍💼 Human Evaluator<br/>Does recommendation<br/>match user intent?"]
        FEEDBACK["📊 Feedback Loop<br/>- Score vs. actual preference<br/>- Genre bias analysis<br/>- Mood accuracy"]
    end

    subgraph "Output & Testing"
        OUTPUT["🎵 Final Recommendations<br/>Top-5 songs with<br/>reasoning"]
        PYTEST["✅ Test Suite<br/>test_recommender.py<br/>- Correctness<br/>- Edge cases<br/>- Bias detection"]
        LOGS["📝 Evaluation Metrics<br/>- Precision<br/>- Recall<br/>- User satisfaction"]
    end

    %% Data Flow - Main Path
    UI -->|natural language| QUERY_ENCODE
    QUERY_ENCODE -->|vector| RETRIEVER
    KNOWLEDGE -->|search| RETRIEVER
    RETRIEVER -->|top-K songs| CONTEXT

    AGENT -->|understands intent| CONTEXT
    CONTEXT -->|structured input| SCORE

    SCORE -->|scored songs| RANK
    RANK -->|ranked list| EXPLAIN

    EXPLAIN -->|recommendations + reasons| OUTPUT
    OUTPUT -->|user sees results| HUMAN_CHECK

    %% Feedback Loop
    HUMAN_CHECK -->|"Does it match?"| FEEDBACK
    FEEDBACK -->|"Update weights/bias?"| SCORE
    FEEDBACK -->|"Improve retriever?"| RETRIEVER

    %% Testing Path
    RANK -->|test fixtures| PYTEST
    PYTEST -->|validation results| LOGS
    LOGS -->|insights| FEEDBACK

    %% Styling
    style UI fill:#e3f2fd
    style QUERY_ENCODE fill:#fff3e0
    style RETRIEVER fill:#fff3e0
    style KNOWLEDGE fill:#fff3e0
    style AGENT fill:#f3e5f5
    style CONTEXT fill:#f3e5f5
    style SCORE fill:#e8f5e9
    style RANK fill:#e8f5e9
    style EXPLAIN fill:#fce4ec
    style HUMAN_CHECK fill:#ffccbc
    style FEEDBACK fill:#ffccbc
    style OUTPUT fill:#fff9c4
    style PYTEST fill:#eeeeee
    style LOGS fill:#eeeeee
```

---

## System Components

### 1. **User Input Layer**
- **Component**: User Query
- **Purpose**: Accept natural language requests from users
- **Example**: "I want upbeat pop songs with a happy vibe"

### 2. **Retrieval Component**
- **Query Encoder**: Converts user's natural language query into a vector representation
- **Retriever**: Searches the knowledge base for the K most similar songs
- **Knowledge Base**: 
  - `songs.csv` with 18 songs and their audio features
  - Pre-computed song embeddings (semantic vectors)
  - Genre/mood mappings and relationships

### 3. **Agent Processing**
- **LLM Agent**: Reads the retrieved songs and user query, understands intent
- **Augmented Context**: Combines retrieved songs + user preferences + metadata to create a rich context for decision-making

### 4. **Recommendation Engine**
- **score_song()**: Distance-based scoring function that evaluates each retrieved song
- **recommend_songs()**: Sorts and ranks songs to produce top-K recommendations

### 5. **Human Evaluation**
- **Explanation Generator**: Creates human-readable reasoning for each recommendation
- **Human Evaluator**: Reviews whether recommendations match the user's actual intent
- **Feedback Loop**: Captures insights about what worked and what didn't

### 6. **Output & Testing**
- **Final Output**: Top-5 recommendations with detailed explanations
- **Test Suite**: Automated tests to verify correctness, catch edge cases, detect biases
- **Evaluation Metrics**: Precision, recall, and user satisfaction scores

---

## Data Flow

### Main Recommendation Flow
```
User Query
    ↓
Query Encoder (text → vector)
    ↓
Retriever (find similar songs)
    ↓
Augmented Context (retrieved songs + metadata)
    ↓
Recommendation Engine (score & rank)
    ↓
Explanation Generator
    ↓
Final Output (Top-K recommendations)
```

### Feedback & Improvement Flow
```
Human Evaluation
    ↓
Feedback (Did it match intent?)
    ↓
Updates to:
    • Scoring weights
    • Retriever parameters
    • Genre/mood bias correction
    ↓
Next iteration (system improves)
```

### Testing & Validation Flow
```
Recommendation Engine
    ↓
Test Suite (correctness, edge cases)
    ↓
Evaluation Metrics (precision, recall)
    ↓
Feedback loop (identify improvement areas)
```

---

## Why RAG Improves the Music Recommender

### 1. **Context Awareness**
- The system retrieves relevant songs **before** making recommendations
- This ensures suggestions are grounded in the actual song catalog, not hallucinated

### 2. **Natural Language Understanding**
- Users can describe their mood or style in plain English
- The LLM agent translates this into structured preferences
- Example: "I want something calming but with a groove" → (energy=0.4, danceability=0.6)

### 3. **Transparency**
- Each recommendation comes with an explanation of **why** it was chosen
- Users understand the reasoning (genre match, mood similarity, etc.)

### 4. **Bias Detection**
- The feedback loop allows humans to identify if the system is over-recommending certain genres
- Evaluation metrics (precision, recall) measure recommendation quality

### 5. **Iterative Improvement**
- Feedback from humans → adjustments to weights and thresholds
- Test suite catches regressions and edge cases
- System improves over time

---

## Example RAG Flow for a User

### Input
```
User: "I love synthwave but want something relaxing, not too energetic"
```

### Retrieval Step
1. Query Encoder converts → vector representation
2. Retriever searches songs.csv and finds:
   - "Night Drive Loop" (synthwave, moody, energy=0.65)
   - "Electric Dreamer" (synthwave, chill, energy=0.55)
   - "Dusk Highway" (synthwave, relaxed, energy=0.45)
   - ... and more

### Agent Processing
1. LLM Agent reads retrieved songs + user query
2. Understands: User wants synthwave genre + low energy + relaxing mood
3. Augments context with preferences: energy=0.4-0.5, mood=relaxed, genre=synthwave

### Recommendation
1. score_song() ranks each song
2. "Dusk Highway" scores highest (genre match + low energy + relaxed mood)
3. Top-5 returned with explanations

### Output
```
1. DUSK HIGHWAY
   Score: 3.8/4.0
   Why: genre match (+2.0) → mood match (+1.0) → energy match (+0.8)
```

### Human Feedback
- User evaluates: "Yes, this matches what I wanted!"
- System logs success → improves future synthwave + relaxing queries

---

## Testing & Validation

### Automated Tests (pytest)
- **Correctness**: Does score_song() return expected values?
- **Ranking**: Are top-K songs ranked in descending score order?
- **Edge Cases**: What happens with minimal user preferences?
- **Bias Detection**: Are recommendations evenly distributed across genres?

### Human Evaluation
- A human expert reviews recommendations
- Checks: Does output match user intent?
- Provides feedback to improve scoring weights

### Evaluation Metrics
- **Precision**: % of recommendations user actually liked
- **Recall**: % of good songs that system found
- **User Satisfaction**: Qualitative feedback on recommendation quality

---

## Implementation Roadmap

### Phase 1: Current System
- ✅ Distance-based scoring
- ✅ CSV-based song catalog
- ✅ CLI interface

### Phase 2: Add RAG Components
- [ ] Song embeddings (convert features → vectors)
- [ ] Query encoder (convert user text → vector)
- [ ] Retriever (semantic search)
- [ ] LLM agent (understand user intent)

### Phase 3: Human Feedback
- [ ] Explanation generator (why was this recommended?)
- [ ] Feedback collection (user satisfaction)
- [ ] Bias detection (genre distribution analysis)

### Phase 4: Continuous Improvement
- [ ] Iterative weight updates based on feedback
- [ ] A/B testing (compare different scoring schemes)
- [ ] Advanced metrics (MRR, NDCG, MAP)

---

## Key Takeaways

1. **RAG ensures accuracy**: Recommendations are grounded in retrieved data, not hallucinated
2. **RAG adds transparency**: Users understand why they got each recommendation
3. **RAG enables improvement**: Feedback loops allow the system to learn and improve
4. **RAG catches bias**: Human evaluation reveals where the system over/under-recommends
5. **RAG is testable**: Automated tests verify correctness; evaluation metrics measure success

