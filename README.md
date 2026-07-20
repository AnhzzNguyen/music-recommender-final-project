# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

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

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Here's the output from the recommender system for a user who likes **pop music, happy mood, high energy (0.8)**:

```
✓ Loaded 18 songs from data/songs.csv

======================================================================
🎵 MUSIC RECOMMENDER RESULTS
======================================================================

User Profile:
  Genre: POP
  Mood: HAPPY
  Energy Level: 0.8/1.0

----------------------------------------------------------------------
TOP 5 RECOMMENDATIONS
----------------------------------------------------------------------

1. SUNRISE CITY
   Artist: Neon Echo
   Genre: Pop | Mood: Happy
   Score: 3.570 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → energy match (+0.245) → acceptable tone (+0.152)

2. GYM HERO
   Artist: Max Pulse
   Genre: Pop | Mood: Intense
   Score: 2.528 ⭐⭐⭐
   Why: genre match (+2.0) → acceptable energy (+0.217) → acceptable tone (+0.166)

3. ROOFTOP LIGHTS
   Artist: Indigo Parade
   Genre: Indie Pop | Mood: Happy
   Score: 1.594 ⭐
   Why: mood match (+1.0) → energy match (+0.240) → acceptable tone (+0.158) → sonic character compatible (+0.128)

4. SOUL SERENADE
   Artist: Velvet Echo
   Genre: Soul | Mood: Sensual
   Score: 0.602 
   Why: acceptable energy (+0.212) → acceptable tone (+0.176) → sonic character match (+0.142)

5. NIGHT DRIVE LOOP
   Artist: Neon Echo
   Genre: Synthwave | Mood: Moody
   Score: 0.601 
   Why: energy match (+0.237) → acceptable tone (+0.178) → sonic character compatible (+0.108)

======================================================================
```

### How to Read the Output

- **Score**: Numerical rating (0–4.0), higher is better
- **Stars**: Visual indicator of match quality (⭐⭐⭐⭐ = excellent, ⭐ = weak)
- **Why**: Breakdown of scoring components:
  - `genre match (+2.0)` — User's preferred genre matches the song
  - `mood match (+1.0)` — User's preferred mood matches the song
  - `energy match (+0.245)` — Song's energy is very close to user preference
  - `acceptable X (+value)` — Song's feature is reasonably close to user preference

### Why This Output Makes Sense

1. **Sunrise City** ranks #1 (3.570) because it's a **perfect match**: same genre (pop), same mood (happy), and similar energy (0.82 vs 0.8)
2. **Gym Hero** ranks #2 (2.528) because it has **genre match** (+2.0) but different mood (intense vs happy)
3. **Rooftop Lights** ranks #3 (1.594) because it has **mood match** (+1.0) but different genre (indie-pop vs pop)
4. **Soul Serenade** and **Night Drive Loop** rank lower because they have **no categorical matches** (wrong genre AND mood), only partial numerical feature similarity

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



