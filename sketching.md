# 🎵 Music Recommender Algorithm Recipe & Sketching

## Algorithm Recipe (Finalized)

```
┌─ ALGORITHM RECIPE ──────────────────────────────────┐
│                                                      │
│  1. FEATURE ENGINEERING                             │
│     └─ Extract: energy, valence, acousticness,     │
│        danceability, mood, genre                    │
│                                                      │
│  2. USER PROFILING                                  │
│     └─ Build preference vector from liked songs    │
│        (average numerical features,                 │
│         most common categorical features)          │
│                                                      │
│  3. SCORING RULE (for each song)                   │
│     └─ Distance-based similarity:                  │
│        Score = Σ(weight_i × feature_score_i)      │
│                                                      │
│  4. FEATURE WEIGHTS (REFINED)                       │
│     ├─ Genre: +2.0 points (categorical match)     │
│     ├─ Mood: +1.0 point (categorical match)       │
│     ├─ Energy: 0.25 (similarity-based)            │
│     ├─ Valence: 0.20 (similarity-based)           │
│     ├─ Acousticness: 0.15 (similarity-based)      │
│     └─ Danceability: 0.10 (similarity-based)      │
│                                                      │
│  5. RANKING RULE (for all songs)                  │
│     └─ Sort by total score DESC                    │
│        └─ Return top-K recommendations             │
│                                                      │
│  6. OUTPUT                                          │
│     └─ Ranked list with scores & explanations     │
└─────────────────────────────────────────────────────┘
```

---

## Data Flow Map

### **End-to-End System Flow**

```
┌─────────────────────────────────────────────────────────────────┐
│                     INPUT: USER PREFERENCES                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  UserProfile object:                                            │
│  ├─ Liked Songs IDs: [2, 4, 9]                                 │
│  ├─ Preferred Genre: "lofi" (most common)                       │
│  ├─ Preferred Mood: "chill" (most common)                       │
│  ├─ Preferred Energy: 0.39 (average of liked songs)             │
│  ├─ Preferred Valence: 0.58 (average of liked songs)            │
│  ├─ Preferred Acousticness: 0.78 (average)                      │
│  └─ Preferred Danceability: 0.60 (average)                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│              PROCESS: THE SCORING LOOP (for each song)           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  For each song in songs.csv:                                    │
│  ┌──────────────────────────────────────────────────────┐       │
│  │ Song 1: "Sunrise City" (pop, happy, 0.82 E, ...)   │       │
│  │   ├─ Genre: pop ≠ lofi → +0.0                      │       │
│  │   ├─ Mood: happy ≠ chill → +0.0                    │       │
│  │   ├─ Energy: |0.39 - 0.82| → 0.43 sim × 0.25      │       │
│  │   ├─ Valence: |0.58 - 0.84| → 0.74 sim × 0.20     │       │
│  │   ├─ Acousticness: |0.78 - 0.18| → 0.60 sim × 0.15│       │
│  │   ├─ Danceability: |0.60 - 0.79| → 0.81 sim × 0.10│       │
│  │   └─ SCORE = 0.366 ❌                               │       │
│  └──────────────────────────────────────────────────────┘       │
│                         ↓                                        │
│  ┌──────────────────────────────────────────────────────┐       │
│  │ Song 2: "Midnight Coding" (lofi, chill, 0.42 E...) │       │
│  │   ├─ Genre: lofi == lofi → +2.0 ✓                  │       │
│  │   ├─ Mood: chill == chill → +1.0 ✓                 │       │
│  │   ├─ Energy: |0.39 - 0.42| → 0.97 sim × 0.25      │       │
│  │   ├─ Valence: |0.58 - 0.56| → 0.98 sim × 0.20     │       │
│  │   ├─ Acousticness: |0.78 - 0.71| → 0.93 sim × 0.15│       │
│  │   ├─ Danceability: |0.60 - 0.62| → 0.98 sim × 0.10│       │
│  │   └─ SCORE = 3.667 ⭐⭐⭐ (PERFECT MATCH!)           │       │
│  └──────────────────────────────────────────────────────┘       │
│                         ↓                                        │
│  ┌──────────────────────────────────────────────────────┐       │
│  │ Song 3, 4, 5, ... [repeat scoring loop]             │       │
│  └──────────────────────────────────────────────────────┘       │
│                                                                  │
│  Result: List of all 18 songs with their scores                │
│  [(Song_ID, Score), (Song_ID, Score), ...]                     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│            OUTPUT: RANKING & TOP-K RECOMMENDATIONS               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Step 1: Sort all songs by score (descending)                   │
│  ┌──────────────────────────────────────────────────────┐       │
│  │ 1. Midnight Coding (lofi) ........... Score: 3.667  │       │
│  │ 2. Library Rain (lofi) .............. Score: 3.523  │       │
│  │ 3. Focus Flow (lofi) ................ Score: 3.301  │       │
│  │ 4. Coffee Shop Stories (jazz) ....... Score: 2.145  │       │
│  │ 5. Spacewalk Thoughts (ambient) .... Score: 1.892  │       │
│  │ 6. Country Roads (country) .......... Score: 1.234  │       │
│  │ ─────────────────────────────────────────────────── │       │
│  │ ... (remaining 12 songs with lower scores)          │       │
│  └──────────────────────────────────────────────────────┘       │
│                                                                  │
│  Step 2: Return top-K (e.g., K=5)                              │
│  ┌──────────────────────────────────────────────────────┐       │
│  │ RECOMMENDATIONS FOR USER:                            │       │
│  │ ────────────────────────────────────────────────────  │       │
│  │ 1. Midnight Coding (lofi, chill) - Score: 3.667     │       │
│  │    Why: Perfect genre & mood match, similar energy   │       │
│  │                                                       │       │
│  │ 2. Library Rain (lofi, chill) - Score: 3.523        │       │
│  │    Why: Same vibe, high acousticness match          │       │
│  │                                                       │       │
│  │ 3. Focus Flow (lofi, focused) - Score: 3.301        │       │
│  │    Why: Same genre, similar energy profile          │       │
│  │                                                       │       │
│  │ 4. Coffee Shop Stories (jazz, relaxed) - Score: 2.145       │       │
│  │    Why: Different genre, but relaxed mood similar   │       │
│  │                                                       │       │
│  │ 5. Spacewalk Thoughts (ambient, chill) - Score: 1.892       │       │
│  │    Why: Chill mood match, low energy (calming)      │       │
│  └──────────────────────────────────────────────────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### **Key Points in the Data Flow**

| Stage | What Happens | Data Structures |
|-------|--------------|-----------------|
| **INPUT** | Extract user's liked songs & compute average preferences | UserProfile object |
| **PROCESS** | Loop through all 18 songs, calculate similarity score for each | List of (Song, Score) tuples |
| **OUTPUT** | Sort by score, return top-K with explanations | Ranked recommendation list |

---

## Point-Weighting Strategies

### **Strategy 1: Hybrid Scoring (Categorical + Numerical)**

This combines **fixed bonus points** for categorical matches with **distance-based similarity** for numerical features.

#### **Categorical Bonuses (Binary Matching)**

```
Genre Match:        +2.0 points (user's preferred genre == song genre)
Mood Match:         +1.0 point  (user's preferred mood == song mood)
```

**Example:**
- User preference: genre=lofi, mood=chill
- Song A: lofi, chill  → +2.0 (genre) + 1.0 (mood) = +3.0 bonus
- Song B: lofi, happy  → +2.0 (genre) + 0.0 (mood) = +2.0 bonus
- Song C: indie-pop, chill → +0.0 (genre) + 1.0 (mood) = +1.0 bonus

#### **Numerical Similarity (Distance-Based)**

For each numerical feature, calculate how close the song is to the user's preference:

```
Feature_Similarity = 1 - |user_preference - song_feature| / max_range

where max_range = 1.0 for energy, valence, acousticness, danceability
```

**Example (Energy):**
```
User prefers energy = 0.7
Song A has energy = 0.75 → similarity = 1 - |0.7 - 0.75| / 1.0 = 0.95
Song B has energy = 0.2  → similarity = 1 - |0.7 - 0.2| / 1.0 = 0.50
Song C has energy = 0.69 → similarity = 1 - |0.7 - 0.69| / 1.0 = 0.99
```

#### **Total Score Formula**

```
Total_Score = Categorical_Bonus + Weighted_Similarity

where:
  Categorical_Bonus = genre_bonus + mood_bonus
  
  Weighted_Similarity = (0.25 × energy_similarity) 
                      + (0.20 × valence_similarity)
                      + (0.15 × acousticness_similarity)
                      + (0.10 × danceability_similarity)
```

**Full Example:**

```
User Profile:
  ├─ preferred_genre: lofi
  ├─ preferred_mood: chill
  ├─ preferred_energy: 0.40
  ├─ preferred_valence: 0.60
  ├─ preferred_acousticness: 0.80
  └─ preferred_danceability: 0.55

Song A: "Midnight Coding" (lofi, chill, 0.42 energy, 0.56 valence, 0.71 acoustic, 0.62 dance)
  ├─ Genre match: lofi == lofi → +2.0
  ├─ Mood match: chill == chill → +1.0
  ├─ Energy similarity: 1 - |0.40 - 0.42| = 0.98 × 0.25 = 0.245
  ├─ Valence similarity: 1 - |0.60 - 0.56| = 0.96 × 0.20 = 0.192
  ├─ Acousticness similarity: 1 - |0.80 - 0.71| = 0.91 × 0.15 = 0.137
  ├─ Danceability similarity: 1 - |0.55 - 0.62| = 0.93 × 0.10 = 0.093
  └─ TOTAL SCORE = 2.0 + 1.0 + 0.245 + 0.192 + 0.137 + 0.093 = 3.667 ⭐

Song B: "Sunrise City" (pop, happy, 0.82 energy, 0.84 valence, 0.18 acoustic, 0.79 dance)
  ├─ Genre match: pop ≠ lofi → +0.0
  ├─ Mood match: happy ≠ chill → +0.0
  ├─ Energy similarity: 1 - |0.40 - 0.82| = 0.42 × 0.25 = 0.105
  ├─ Valence similarity: 1 - |0.60 - 0.84| = 0.76 × 0.20 = 0.152
  ├─ Acousticness similarity: 1 - |0.80 - 0.18| = 0.38 × 0.15 = 0.057
  ├─ Danceability similarity: 1 - |0.55 - 0.79| = 0.76 × 0.10 = 0.076
  └─ TOTAL SCORE = 0.0 + 0.0 + 0.105 + 0.152 + 0.057 + 0.076 = 0.390 ❌
```

**Interpretation:**
- Song A scores **3.667** (excellent match: same genre, same mood, similar vibe)
- Song B scores **0.390** (poor match: different genre, different mood, very different energy)

---

### **Why This Weighting Works**

| Component | Weight | Reasoning |
|-----------|--------|-----------|
| **Genre Bonus** | +2.0 (highest) | Categorical anchor; staying in same genre is valuable |
| **Mood Bonus** | +1.0 (medium) | Semantic intent; "chill" means you want relaxation |
| **Energy** | 0.25 (highest numerical) | Strongest vibe indicator; most noticeable difference |
| **Valence** | 0.20 | Captures emotional tone (happy vs dark) |
| **Acousticness** | 0.15 | Defines sonic character but less critical |
| **Danceability** | 0.10 (lowest) | Secondary texture; less important than core vibe |

**Key Insight:** By separating categorical matches (+2.0, +1.0) from numerical similarity (0.25, 0.20, etc.), we:
- ✅ Reward "staying in the user's safe zone" (same genre/mood)
- ✅ Still find great matches outside that zone if the vibe is right
- ✅ Avoid over-penalizing genre/mood mismatches when audio features align

---

## Ranking Rule (For Ordering Recommendations)

Once all songs have scores, rank them:

```python
# Pseudocode
def rank_songs(user_profile, all_songs, top_k=5):
    """
    Score and rank all songs for a user.
    
    Returns: Top-K recommendations sorted by score (highest first)
    """
    scores = []
    for song in all_songs:
        score = calculate_score(user_profile, song)
        scores.append((song, score))
    
    # Sort by score descending
    ranked = sorted(scores, key=lambda x: x[1], reverse=True)
    
    # Return top-K (and optionally tie-break by tempo variation for diversity)
    return ranked[:top_k]
```

### **Tie-Breaking Strategy**

If two songs have identical scores, break ties by:
1. **Tempo diversity** — prefer songs with different tempos from user's recent plays
2. **Alphabetical order** — as a stable fallback
3. **Newer song ID** — reward newly added songs for exploration

---

## Test Cases to Validate

### **Test Case 1: Perfect Match**
- User likes: lofi, chill, energy 0.4, valence 0.6
- Song: lofi, chill, energy 0.42, valence 0.59
- Expected: High score (3.5+) ✅

### **Test Case 2: Genre Match, Vibe Mismatch**
- User likes: lofi, chill, energy 0.4
- Song: lofi, intense, energy 0.9
- Expected: Medium score (2.0–2.5) due to genre bonus but low similarity ⚠️

### **Test Case 3: Opposite Genre, Aligned Vibe**
- User likes: lofi, chill, energy 0.4, valence 0.6
- Song: ambient, peaceful, energy 0.35, valence 0.7
- Expected: Medium-high score (1.0–1.5 similarity bonus, no genre/mood bonus) 🔄

### **Test Case 4: Complete Opposite**
- User likes: lofi, chill, energy 0.4
- Song: metal, aggressive, energy 0.95
- Expected: Low score (<0.5) ❌

---

## Implementation Checklist

- [ ] Load songs from CSV
- [ ] Build UserProfile by averaging liked songs' features
- [ ] Implement `calculate_score()` function
- [ ] Implement `rank_songs()` function with tie-breaking
- [ ] Test on all 4 cases above
- [ ] Handle edge case: user with 0 liked songs (use default profile)
- [ ] Add explanation of why each song was recommended

---

## Notes & Future Enhancements

### **Current Limitations**
- Fixed weights (could be tuned per user or per genre)
- No collaborative filtering (only content-based)
- Small dataset (18 songs) — may have limited recommendations

### **Possible Enhancements**
- **Tune weights dynamically** based on user feedback (A/B testing)
- **Add diversity penalty** to avoid recommending too many similar songs
- **Incorporate collaborative filtering** as dataset grows
- **Learn genre embeddings** to recommend across similar genres
- **Add time-decay** to prefer recently popular songs

---

## Quick Reference: Formula Summary

```
Score(song) = Categorical_Bonus + Numerical_Similarity

Categorical_Bonus = (2.0 if genre matches, else 0) 
                  + (1.0 if mood matches, else 0)

Numerical_Similarity = Σ(weight_i × (1 - distance_i))

where:
  weight_energy = 0.25
  weight_valence = 0.20
  weight_acousticness = 0.15
  weight_danceability = 0.10
  distance_i = |user_feature_i - song_feature_i| / max_range
```

---

**Status:** ✅ Recipe finalized and ready for implementation
