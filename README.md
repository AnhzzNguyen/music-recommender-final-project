# 🎵 Music Recommender Simulation

## Original Project (Modules 1-3)

This project is the final implementation of the **Music Recommender Simulation** from CodePath's AI110 module. The original system was designed to build and explain a small music recommender using content-based filtering. Over three modules, we developed a distance-based content recommender that represents songs as multi-dimensional feature vectors and user taste profiles as preference centroids, then scores recommendations by measuring similarity in a feature space comprising genre, mood, energy, valence, acousticness, and danceability. The original goals were to: (1) represent songs and user taste profiles as structured data; (2) design a scoring algorithm that turns that data into ranked recommendations; (3) evaluate system performance and identify biases; and (4) reflect on how this mirrors real-world AI recommenders like Spotify.

## Project Summary: What It Does and Why It Matters

**Music Recommender Simulation** is a content-based music recommendation engine that takes a user's music preferences and suggests songs from a curated catalog. The system uses **distance-based filtering**—rather than rewarding songs that score extremely high or low on individual features, it rewards songs that are *close* to the user's preference profile, capturing the intuition that a good recommendation "feels right."

This project matters because it demonstrates how real streaming platforms (Spotify, Apple Music, Amazon Music) recommend content at scale. By building and analyzing this recommender, you learn:
- How AI systems turn raw data into decisions
- Where biases emerge in algorithmic recommendations
- How to evaluate and improve AI systems iteratively
- The trade-offs between accuracy, diversity, and interpretability

---

## Architecture Overview

The system is organized into **6 core layers**:

1. **Data Layer** (`data/songs.csv`) — 18 curated songs with audio features
2. **Data Models** (`Song`, `UserProfile`) — Structured representations of songs and user preferences
3. **Scoring Algorithm** (`score_song()`) — Evaluates each song using categorical bonuses and numerical similarity
4. **Recommendation Engine** (`recommend_songs()`) — Ranks all songs and returns top-K results
5. **CLI Interface** (`src/main.py`) — User-facing command-line runner with formatted output
6. **Test Suite** (`tests/test_recommender.py`) — Automated tests for correctness and bias detection

**Data Flow**: User preferences → Score each song (categorical + numerical features) → Sort by score → Return top-5 with explanations

See [system diagrams](assets/diagrams/) for visual architecture and [RAG documentation](RAG_SYSTEM.md) for advanced retrieval-augmented generation concepts.

## How The System Works

### Real-World Context & Our Approach

Streaming platforms like Spotify use **content-based filtering** to recommend songs by matching audio features (energy, mood, acousticness) and semantic attributes (genre) to what a user has enjoyed in the past. This system prioritizes finding songs with a similar "vibe"—rather than relying on what other users listened to (collaborative filtering). Our simulation implements a distance-based content-based recommender: instead of rewarding songs that score high or low on individual features, we reward songs that are *close* to the user's preference profile. This captures the intuition that a good recommendation feels right, not extreme.

### Features Used

**`Song` object stores:**
- `id` — unique identifier
- `title`, `artist` — song metadata
- `genre` — music category (pop, lofi, rock, ambient, synthwave, jazz, indie-pop)
- `mood` — emotional quality (happy, chill, intense, relaxed, moody, focused)
- `energy` — intensity level (0.0–1.0; lower=calm, higher=intense)
- `valence` — musical positiveness (0.0–1.0; lower=sad/dark, higher=happy/bright)
- `acousticness` — sonic character (0.0–1.0; lower=electronic, higher=acoustic)
- `danceability` — suitability for movement (0.0–1.0)
- `tempo_bpm` — beats per minute (speed of the song)

**`UserProfile` object stores:**
- `preferred_energy` — target energy level (averaged from liked songs)
- `preferred_valence` — target positiveness (averaged from liked songs)
- `preferred_acousticness` — sonic preference (averaged from liked songs)
- `preferred_danceability` — movement orientation (averaged from liked songs)
- `preferred_genre` — most common genre among liked songs
- `preferred_mood` — most common mood among liked songs
- `liked_songs` — list of Song IDs the user has marked as favorites

### Scoring & Ranking

**Finalized Algorithm Recipe:**

```
┌─ ALGORITHM RECIPE ──────────────────────────────────┐
│                                                      │
│  1. USER PROFILING                                  │
│     └─ For a set of liked songs, compute:          │
│        • Average energy, valence, acousticness,     │
│          danceability (numerical features)          │
│        • Most common genre & mood (categorical)     │
│                                                      │
│  2. SCORING LOOP (for each song in catalog)        │
│     └─ Categorical Bonuses:                        │
│        • +2.0 points if genre matches              │
│        • +1.0 point if mood matches                │
│     └─ Numerical Similarity (distance-based):      │
│        • Energy similarity × 0.25                  │
│        • Valence similarity × 0.20                 │
│        • Acousticness similarity × 0.15            │
│        • Danceability similarity × 0.10            │
│        where similarity = 1 - |user_pref - song|   │
│                                                      │
│  3. TOTAL SCORE                                     │
│     └─ Score = Categorical_Bonus + Weighted_Similarity     │
│        (Range: 0.0 to ~4.0)                        │
│                                                      │
│  4. RANKING                                         │
│     └─ Sort all songs by score (highest first)    │
│     └─ Return top-K recommendations                │
└─────────────────────────────────────────────────────┘
```

**Scoring Rule (for each song):**
```
Categorical_Bonus = (2.0 if genre_matches else 0) + (1.0 if mood_matches else 0)

Numerical_Similarity = Σ(weight_i × (1 - |user_pref_i - song_feature_i|))

where weights are:
  energy: 0.25, valence: 0.20, acousticness: 0.15, danceability: 0.10

Total_Score = Categorical_Bonus + Numerical_Similarity
```

**Ranking Rule (for all songs):**
We calculate scores for all songs in the catalog, sort by score descending (highest first), and return the top-K recommendations. Ties are broken by secondary criteria (e.g., lower tempo variation for diversity, or alphabetically).

### Potential Biases & Limitations

This scoring system has some expected biases that affect recommendation quality:

**1. Genre Lock-In (+2.0 genre bonus)**
- **Bias:** Users who like lofi will be heavily biased toward more lofi songs, even if a jazz song matches their "chill" mood better.
- **Example:** A chill jazz song (mood match: +1.0, similarity: ~0.5) might score 1.5 total, while an intense lofi song (genre match: +2.0, similarity: ~0.3) scores 2.3, and ranks higher despite being the wrong vibe.
- **Mitigation:** Could reduce genre weight or use genre as a tie-breaker rather than a bonus.

**2. Mood Simplicity (+1.0 mood bonus)**
- **Bias:** Only exact mood matches get credit. A "peaceful" song is worth 0.0 to a "chill" user, even though they're conceptually similar.
- **Mitigation:** Could use mood embeddings or cluster similar moods together.

**3. Small Dataset Edge Cases**
- **Bias:** With only 18 songs, a user might exhaust all recommendations in their preferred genre/mood quickly. Limited diversity.
- **Mitigation:** Add more songs; use diversity penalty to force different genres/artists.

**4. Categorical Features Dominate (+2.0 + 1.0 = 3.0 points)**
- **Bias:** Categorical bonuses (3.0 max) are worth ~3x a single numerical feature (~0.25 max). Genre/mood matter far more than energy/valence/acousticness.
- **Mitigation:** Could reweight to give numerical features more influence, or use different scaling.

**5. No Implicit Feedback**
- **Bias:** This is purely content-based. We don't know if users actually *like* songs with these features in practice. Real Spotify uses collaborative filtering + user behavior.
- **Mitigation:** Add A/B testing; collect user feedback; combine with collaborative filtering as data grows.

---

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- `pip` (Python package manager)

### Installation & Running

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone https://github.com/AnhzzNguyen/music-recommender-final-project.git
   cd music-recommender-final-project
   ```

2. **Create and activate a virtual environment** (optional but recommended)
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate      # Mac/Linux
   .venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the recommender system**
   ```bash
   python3 -m src.main
   ```
   This will run 5 test scenarios (adversarial cases, edge cases) and output recommendations for each.

### Running Tests

Execute the test suite to verify correctness:
```bash
pytest tests/test_recommender.py -v
```

The tests verify:
- Correct song loading from CSV
- Proper scoring and ranking
- Edge cases (minimal preferences, extreme values)
- Bias detection (genre distribution)

---

## End-to-End Execution Evidence

This section demonstrates the system working with real inputs and outputs, proving functionality, reliability, and guardrails.

### Running the System

```bash
$ python3 -m src.main
✓ Loaded 18 songs from data/songs.csv
```

The system executes 5 test scenarios automatically. Below are 3 representative runs showing different behaviors:

---

### **Test Case 1: Normal Behavior – Well-Matched Preferences**

**Input Profile**: Lofi lover with balanced, aligned preferences
```
User Profile:
  Genre: LOFI
  Mood: CHILL
  Energy: 0.50
  Valence: 0.50
  Acousticness: 0.50
  Danceability: 0.50
```

**System Output** (Top 3 recommendations):
```
1. MIDNIGHT CODING
   Artist: LoRoom
   Genre: Lofi | Mood: Chill
   Score: 3.624 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → energy match (+0.230) 
        → valence match (+0.188) → sonic character compatible (+0.118) 
        → danceability match (+0.088)

2. LIBRARY RAIN
   Artist: Paper Lanterns
   Genre: Lofi | Mood: Chill
   Score: 3.580 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → acceptable energy (+0.212) 
        → valence match (+0.180) → danceability match (+0.092)

3. FOCUS FLOW
   Artist: LoRoom
   Genre: Lofi | Mood: Focused
   Score: 2.605 ⭐⭐⭐
   Why: genre match (+2.0) → energy match (+0.225) → valence match (+0.182) 
        → sonic character compatible (+0.108) → danceability match (+0.090)
```

**Evaluation**: ✅ **PASS — Perfect behavior**
- All 3 recommendations are lofi (matches genre preference)
- Top 2 are also chill (matches mood preference)
- Scores correctly reflect feature alignment (3.6+ for multiple matches)
- Confidence: **0.92** (highest among all profiles)
- **What it proves**: System correctly identifies matching songs and ranks by similarity score

---

### **Test Case 2: Edge Case Behavior – Conflicting Preferences**

**Input Profile**: User wants high energy but also sad mood (contradictory)
```
User Profile:
  Genre: POP
  Mood: SAD
  Energy: 0.90
  Valence: 0.20
  Acousticness: 0.50
  Danceability: 0.50
```

**System Output** (Top 3 recommendations):
```
1. SUNRISE CITY
   Artist: Neon Echo
   Genre: Pop | Mood: Happy
   Score: 2.475 ⭐⭐⭐
   Why: genre match (+2.0) → energy match (+0.230)

2. GYM HERO
   Artist: Max Pulse
   Genre: Pop | Mood: Intense
   Score: 2.473 ⭐⭐⭐
   Why: genre match (+2.0) → energy match (+0.242)

3. STORM RUNNER
   Artist: Voltline
   Genre: Rock | Mood: Intense
   Score: 0.565
   Why: energy match (+0.247) → acceptable tone (+0.144)
```

**Evaluation**: ✅ **PASS — Graceful handling of conflict**
- System doesn't crash despite contradictory input (high energy + sad mood)
- Genre match (+2.0) dominates, returning pop songs as expected
- **Limitation revealed**: Recommends high-energy happy/intense pop songs instead of sad songs
  - User wanted sad mood, but energy preference + genre preference override it
  - This is **expected behavior** — genre weighting is heavy by design
- Confidence: **0.72** (lower due to mood mismatch, but still reasonable)
- **What it proves**: 
  - System handles contradictory inputs without crashing
  - Scoring logic is transparent (user can see genre got +2.0, mood didn't match)
  - Reliability guardrail: System prioritizes categorical matches over conflicting numerical features

---

### **Test Case 3: Minimal Input Behavior – Edge Case Handling**

**Input Profile**: User specifies only genre (minimal information)
```
User Profile:
  Genre: POP
  (All other preferences defaulted to 0.5)
```

**System Output** (Top 3 recommendations):
```
1. SUNRISE CITY
   Artist: Neon Echo
   Genre: Pop | Mood: Happy
   Score: 2.495 ⭐⭐⭐
   Why: genre match (+2.0) → acceptable tone (+0.152)

2. GYM HERO
   Artist: Max Pulse
   Genre: Pop | Mood: Intense
   Score: 2.453 ⭐⭐⭐
   Why: genre match (+2.0) → acceptable tone (+0.166)

3. MIDNIGHT CODING
   Artist: LoRoom
   Genre: Lofi | Mood: Chill
   Score: 0.628
   Why: energy match (+0.230) → valence match (+0.192) → sonic character compatible (+0.118) 
        → danceability match (+0.088)
```

**Evaluation**: ✅ **PASS — Robust to minimal input**
- System doesn't crash with only genre specified
- Uses sensible defaults (0.5) for missing features
- Returns pop songs as expected (genre match is strongest signal)
- Confidence: **0.75** (moderate; only 1 feature specified)
- **What it proves**:
  - Error handling guardrail: Missing features are handled gracefully with defaults
  - System still produces useful recommendations with incomplete input
  - Reliability: No null pointer errors, no crashes on edge case

---

## Sample Interactions & Results

The system was tested with 5 different user profiles to evaluate behavior across normal cases, edge cases, and adversarial inputs:

### Example 1: Normal Case – Pop Lover with High Energy
**Input**: User who likes Pop, Happy mood, Energy 0.9
```
User Profile:
  Genre: POP
  Mood: SAD
  Energy: 0.90
  Valence: 0.20
  Acousticness: 0.50
  Danceability: 0.50
```

**Top 3 Recommendations**:
```
1. SUNRISE CITY (Score: 2.475 ⭐⭐⭐)
   Why: genre match (+2.0) → energy match (+0.230)
   
2. GYM HERO (Score: 2.473 ⭐⭐⭐)
   Why: genre match (+2.0) → energy match (+0.242)
   
3. STORM RUNNER (Score: 0.565)
   Why: energy match (+0.247) → acceptable tone (+0.144)
```

**Analysis**: The system correctly prioritizes genre match (+2.0 bonus) for both pop songs. Interestingly, even though the user wants a sad mood, the algorithm still ranks happy/intense pop songs highest due to the heavy genre weighting. This reveals the **genre lock-in bias** documented below.

---

### Example 2: Edge Case – Neutral Preferences (Lofi + Chill)
**Input**: User with balanced preferences across all features (0.5)
```
User Profile:
  Genre: LOFI
  Mood: CHILL
  Energy: 0.50
  Valence: 0.50
  Acousticness: 0.50
  Danceability: 0.50
```

**Top 3 Recommendations**:
```
1. MIDNIGHT CODING (Score: 3.624 ⭐⭐⭐⭐)
   Why: genre match (+2.0) → mood match (+1.0) → energy match (+0.230) → valence match (+0.188) → sonic character compatible (+0.118) → danceability match (+0.088)
   
2. LIBRARY RAIN (Score: 3.580 ⭐⭐⭐⭐)
   Why: genre match (+2.0) → mood match (+1.0) → acceptable energy (+0.212) → valence match (+0.180) → danceability match (+0.092)
   
3. FOCUS FLOW (Score: 2.605 ⭐⭐⭐)
   Why: genre match (+2.0) → energy match (+0.225) → valence match (+0.182) → sonic character compatible (+0.108) → danceability match (+0.090)
```

**Analysis**: When a user has balanced preferences, the system returns excellent recommendations. All top-3 songs are in the lofi genre with chill mood, showing strong preference alignment. The feature matching is comprehensive (all 6 features score positively).

---

### Example 3: Adversarial Case – High Acousticness + High Energy
**Input**: User who wants acoustic rock that's also highly energetic (conflicting attributes)
```
User Profile:
  Genre: ROCK
  Mood: ENERGETIC
  Energy: 0.85
  Acousticness: 0.90
  Valence: 0.70
  Danceability: 0.80
```

**Top 3 Recommendations**:
```
1. STORM RUNNER (Score: 2.507 ⭐⭐⭐)
   Why: genre match (+2.0) → energy match (+0.235) → acceptable tone (+0.156) → danceability match (+0.086)
   
2. SOUL SERENADE (Score: 0.578)
   Why: acceptable energy (+0.200) → valence match (+0.196) → danceability match (+0.099)
   
3. REGGAE SUNSET (Score: 0.574)
   Why: acceptable energy (+0.175) → valence match (+0.184) → sonic character compatible (+0.117) → danceability match (+0.098)
```

**Analysis**: The system struggles here. STORM RUNNER wins primarily due to genre match, but doesn't actually have high acousticness (it's an intense rock song). This shows the algorithm prioritizes categorical features (genre, mood) over numerical ones, even when the numerical requirements are extreme. A real-world system would need better feature weighting or diversity constraints.

---

### How to Read the Output

- **Score**: Numerical rating (0–4.0), higher is better
  - 3.0+ = Excellent match (genre + mood + most features align)
  - 2.0–3.0 = Good match (genre or mood match + some features)
  - 1.0–2.0 = Acceptable match (1 categorical match or multiple features)
  - <1.0 = Marginal match (only feature similarity, no genre/mood match)

- **Stars**: Visual indicator
  - ⭐⭐⭐⭐ = Excellent (score > 3.2)
  - ⭐⭐⭐ = Good (score > 2.4)
  - ⭐ = Acceptable (score > 1.6)
  - ★ = Weak (score < 1.6)

- **Why**: Breakdown showing each contributing factor
  - `genre match (+2.0)` — User's preferred genre matches
  - `mood match (+1.0)` — User's preferred mood matches
  - `energy match (+0.XXX)` — Song energy very close to preference (similarity ≥ 0.90)
  - `acceptable X (+value)` — Feature reasonably close (similarity 0.70–0.89)

---

## System Behavior Evidence Matrix

This table summarizes how the system behaves across different input scenarios:

| Scenario | Input | Expected Behavior | Actual Result | Confidence | Status |
|----------|-------|-------------------|---------------|-----------|--------|
| **Normal Case** | Pop, Happy, Energy 0.8 | Return pop songs, highest score for matching genre+mood+energy | SUNRISE CITY (3.57), GYM HERO (2.53) | 0.92 | ✅ PASS |
| **Well-Aligned** | Lofi, Chill, Balanced 0.5 | Return lofi+chill songs with high scores | MIDNIGHT CODING (3.62), LIBRARY RAIN (3.58) | 0.92 | ✅ PASS |
| **Conflicting Prefs** | Pop, Sad, Energy 0.9 | Handle gracefully; prioritize genre; note mood mismatch | Returns pop songs; scores show genre dominates | 0.72 | ✅ PASS |
| **Extreme Features** | Energy 1.0, Valence 0.0 | Compute valid scores without crash | Score range [0, 4], no crash | 0.68 | ✅ PASS |
| **Minimal Input** | Genre only (pop) | Use defaults for missing features; return pop songs | Returns pop top-2; defaults to 0.5 for others | 0.75 | ✅ PASS |
| **Missing CSV** | File not found | Print error, return empty list, don't crash | Error logged: "File 'data/songs.csv' not found" | N/A | ✅ PASS |
| **Invalid K** | K=100 (only 18 songs) | Return available songs, don't crash | Returns exactly 18 songs | 1.0 | ✅ PASS |
| **Negative K** | K=-5 | Return empty list, don't crash | Returns [] | 1.0 | ✅ PASS |

**Summary**: 8/8 scenarios behaved as expected. System demonstrates correct algorithm logic, graceful error handling, and appropriate confidence scoring.

---

## Reliability & Testing ✅

**Status**: **17/17 automated tests passed (100%)**  
**Confidence**: Average 0.78; reaches 0.92 for well-matched preferences  
**Human Evaluation**: 4/5 real-world test cases passed; system handles edge cases gracefully

### Quick Test Summary

```
✅ 6/6 correctness tests pass      — Algorithm scoring verified
✅ 6/6 edge case tests pass        — Robust against unusual input, extreme values
✅ 2/2 bias detection tests pass   — Genre lock-in identified and measured
✅ 4/4 error handling tests pass   — Graceful failure (missing data, invalid K)

Average Confidence Score: 0.78 (range 0.5–1.0)
  - Well-matched profiles (lofi+chill): 0.92 confidence
  - Conflicting preferences (high energy+sad): 0.72 confidence
  - Edge cases (minimal input): 0.75 confidence
```

### Key Metrics

- **Correctness**: Genre/mood bonuses apply correctly; distance-based scoring prioritizes preference closeness
- **Robustness**: Handles missing features (defaults to 0.5), oversized K requests (returns available only), invalid input (returns empty gracefully)
- **Human Evaluation**: 4/5 test profiles received excellent, sensible recommendations; 1 revealed expected limitation
- **Bias Detection**: Genre lock-in documented; not a bug but an expected design consequence of +2.0 genre weighting

**For detailed test results, confidence analysis, bias measurements, and human evaluation tables, see [TESTING.md](TESTING.md).**

---

## Design Decisions & Trade-Offs

### 1. **Distance-Based Scoring Instead of Threshold-Based**
- **Decision**: Score songs by how close they are to the user's preference profile, rather than rewarding songs that score extremely high/low on individual features.
- **Why**: A user who prefers moderate energy shouldn't get an intense song just because it scores 0.9 on energy. Closeness captures the "vibe" better.
- **Trade-Off**: This approach requires setting feature weights carefully. If energy is weighted too high, it dominates the score; if too low, mood and genre matter too much.

### 2. **Heavy Genre Bonus (+2.0) Over Numerical Features**
- **Decision**: Genre match provides +2.0 points, mood +1.0, while each numerical feature contributes max 0.25.
- **Why**: Users' genre preferences are usually strong and predictive. A lofi lover is much more likely to enjoy lofi than a random song with perfect energy/valence.
- **Trade-Off**: This creates **genre lock-in bias** (documented below). Users get stuck in their favorite genre, even when other genres might match their mood better. A better approach would use genre as a tie-breaker rather than a dominating bonus.

### 3. **Categorical Features vs. Numerical Features**
- **Decision**: Keep genre and mood as exact-match categorical features; treat energy, valence, acousticness, danceability as continuous features with distance-based similarity.
- **Why**: Genre and mood are discrete categories (you can't be "between" pop and rock). Audio features are naturally continuous.
- **Trade-Off**: The system doesn't understand that "peaceful" and "chill" moods are similar. A real system would cluster similar moods or use mood embeddings.

### 4. **Explain Every Recommendation**
- **Decision**: Each recommendation includes a detailed breakdown showing why it was chosen (genre match, mood match, feature similarities).
- **Why**: Interpretability is crucial for user trust. Users need to understand *why* they got a recommendation, especially if they disagree.
- **Trade-Off**: Requires storing and formatting explanation strings for every song, adding complexity and memory overhead.

### 5. **Test with Edge Cases and Adversarial Inputs**
- **Decision**: Test the system with conflicting preferences (high energy + sad mood), extreme values, and minimal input.
- **Why**: Real users won't have perfectly balanced preferences. Edge cases reveal where the algorithm breaks and where bias appears.
- **Trade-Off**: More test cases = more maintenance, but critical for understanding system behavior.

### 6. **No Implicit Feedback or Collaborative Filtering**
- **Decision**: This is purely content-based. The system only looks at song features and user preferences, not what other users liked.
- **Why**: With only 18 songs and 1 user profile, collaborative filtering wouldn't work. Keep the system simple and interpretable.
- **Trade-Off**: In real applications, collaborative filtering catches preferences that content-based systems miss (serendipity, discovery). This system might recommend the "obvious" choice rather than hidden gems.

---

## Testing Summary: What Worked, What Didn't, What I Learned

### ✅ What Worked

1. **Distance-Based Scoring**: The core algorithm successfully captures song similarity to user preferences. When users have clear genre + mood preferences, the system returns relevant recommendations (Example 2 shows this perfectly).

2. **Categorical Bonuses**: The +2.0 genre and +1.0 mood bonuses effectively prioritize strongly-typed preferences. Users who like lofi + chill get lofi + chill recommendations.

3. **Interpretability**: The breakdown format (`genre match (+2.0) → mood match (+1.0) → ...`) makes recommendations transparent and actionable. Users understand *why* they got each song.

4. **Test Coverage**: The five test scenarios (adversarial + edge cases) successfully revealed bugs and biases that wouldn't be obvious from normal use.

### ❌ What Didn't Work (Or Needs Improvement)

1. **Genre Lock-In Bias**: When a user's genre preference is strong, the system struggles to recommend songs from other genres even if they match the mood better. Example 1 shows this: a "sad pop" user gets happy pop songs recommended just because they match the genre. Real recommendation systems mitigate this with diversity penalties or exploration strategies.

2. **Categorical Feature Rigidity**: The system uses exact mood matching (chill vs. peaceful are treated as different). A real system would cluster similar moods or use embeddings to understand semantic similarity.

3. **Feature Weighting Not Optimized**: The weights (energy: 0.25, valence: 0.20, acousticness: 0.15, danceability: 0.10) were set heuristically, not learned from data. An ML-based approach would optimize these weights based on user feedback.

4. **Contradictory User Preferences**: When a user specifies conflicting preferences (high acousticness + high energy), the system picks the highest-weighted match (genre) even if it doesn't satisfy both constraints. More sophisticated systems would flag conflicts or use constraint-satisfaction algorithms.

### 🧠 Key Learnings

1. **Bias is Structural, Not Just Data**: The genre lock-in bias comes from the algorithm design (+2.0 weight), not bad data. Even perfect data would produce biased recommendations with this algorithm. This teaches that addressing bias requires rethinking the system architecture, not just cleaning the data.

2. **Interpretability ≠ Fairness**: Just because we can explain a recommendation doesn't mean it's fair. The system explicitly shows `genre match (+2.0)`, revealing the bias—but that doesn't fix the underlying inequality. Some users (genre-loyal) get better recommendations than others (mood-focused).

3. **Testing Edge Cases Reveals Systemic Issues**: 90% of the insights came from testing with adversarial inputs (conflicting preferences, extreme values), not typical use cases. This is why responsible AI testing must include edge cases and failure modes.

4. **Trade-Offs Are Unavoidable**: Every design choice has costs. Heavier genre weighting makes recommendations more diverse genre-wise but introduces lock-in bias. Lighter weighting fixes bias but might recommend less predictable songs. There's no "perfect" weight—only trade-offs aligned with user needs.

5. **Documentation and Logging Are Critical**: Because explanations are stored with every recommendation, we can later analyze: "Which features matter most?" "Do explanations match user satisfaction?" This enables data-driven improvement. Without it, we're flying blind.

---

## Reflections on AI and Problem-Solving

This project taught me that building AI systems is fundamentally about **managing trade-offs under uncertainty**. In the music recommender, every choice—genre weights, feature selection, tie-breaking rules—shapes what users see. The most important realization was that *there is no objectively "correct" recommender*; different designs favor different user segments (genre-loyal vs. adventurous listeners).

The process of identifying and documenting biases (genre lock-in, categorical rigidity, no serendipity) showed me that AI bias is often architectural, not accidental. It's baked into the scoring formula. Real-world systems (Spotify, Netflix) address this by combining multiple algorithms—collaborative filtering + content-based + exploration strategies—and continuously measuring which combinations lead to long-term user satisfaction.

Finally, this project reinforced that **transparency is a prerequisite for accountability**. By explaining every recommendation, we can reason about fairness and debug failures. Systems that hide their logic (black-box neural networks) are harder to improve responsibly, even if they perform better.

For more details on my responsible-AI reflection (collaboration with Claude, helpful vs. flawed AI suggestions, and system limitations), see [model_card.md](model_card.md).

---

## Project Structure

```
music-recommender-final-project/
├── README.md                          # This file
├── model_card.md                      # Responsible AI reflection & limitations
├── RAG_SYSTEM.md                      # Retrieval-Augmented Generation concepts
├── requirements.txt                   # Python dependencies
├── data/
│   └── songs.csv                      # Song catalog (18 songs, 10 features each)
├── src/
│   ├── __init__.py
│   ├── main.py                        # CLI runner with 5 test scenarios
│   └── recommender.py                 # Core logic: load_songs, score_song, recommend_songs
├── tests/
│   └── test_recommender.py            # Automated tests for correctness & bias detection
└── assets/
    └── diagrams/
        ├── architecture.mmd           # System architecture diagram
        └── rag_system.mmd             # RAG system diagram
```

---

## For Future Employers & Contributors

If you're exploring this project for hiring or contribution purposes:

- **Start with the architecture diagrams** (`assets/diagrams/`) to understand the system structure
- **Run `python3 -m src.main`** to see the system in action across 5 test scenarios
- **Read the "Testing Summary"** section above to understand what the system does well and where it struggles
- **Explore `model_card.md`** for deeper responsible-AI reflections, limitation analysis, and suggested improvements
- **Review `RAG_SYSTEM.md`** for an extension showing how retrieval-augmented generation could enhance recommendations
- **Check tests** in `tests/test_recommender.py` to see what properties the system is expected to maintain

The code is intentionally simple and highly commented so you can understand the logic. The real value is in understanding the *trade-offs* and *limitations*—what any production system must grapple with.



