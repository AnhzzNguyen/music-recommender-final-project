# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

MoodMatch 1.0  

---

## 2. Intended Use  

This recommender is designed to suggest songs based on a listener's mood and musical preferences. It takes input like your favorite genre, current mood, energy level, and other sonic features, then finds songs that match that vibe. The system is meant for classroom exploration and prototyping, not for real-world use. It assumes users can describe their preferences clearly and that the dataset contains a reasonable variety of songs. The goal is to understand how simple scoring rules can drive music discovery.  

---

## 3. How the Model Works  

The system assigns each song a score based on how well it matches your preferences. It looks at six features: genre, mood, energy, valence (happiness), acousticness, and danceability. Genre and mood are treated as yes-or-no matches. If a song matches your genre, it gets 2 points. If it matches your mood, it gets 1 point. The four numerical features (energy, valence, acousticness, danceability) are scored by distance. For each one, the system calculates how different it is from your preference. A song that matches your energy level gets more points than one that is far off. All four are weighted: energy matters most (0.25), then valence (0.20), then acousticness (0.15), and finally danceability (0.10). The total score is the sum of all these parts. The system then ranks all songs by score and returns the top 5.

---

## 4. Data  

The dataset contains 18 songs across 10 genres including lofi, pop, rock, ambient, jazz, electronic, blues, country, classical, soul, hip-hop, folk, and reggae. Each song has 10 attributes: id, title, artist, genre, mood, energy, tempo, valence, danceability, and acousticness. The moods represented are chill, happy, intense, focused, moody, sensual, uplifting, peaceful, melancholic, nostalgic, groovy, relaxed, confident, and introspective. The dataset is small and was not modified. It does not capture all musical taste dimensions like popularity, cultural context, language, or instrumentation. It also lacks representation for some emerging genres and moods, so recommendations may not reflect the full spectrum of available music.  

---

## 5. Strengths  

The system works well for users with clear, matching preferences. When a user specifies both genre and mood, the recommendations are highly accurate. For example, a lofi listener who wants chill music gets excellent lofi chill recommendations. The system correctly captures that genre and mood are the strongest signals for music taste. It also handles missing information gracefully. When a user only specifies genre, the system falls back to default preferences for the numerical features and still produces reasonable matches. The scoring rules are simple and interpretable, so you can explain to a user exactly why a song was recommended. The system does not crash on contradictory preferences and instead makes sensible tradeoffs.  

---

## 6. Limitations and Bias 

### Genre Dominance Overshadows Mood

The scoring system heavily prioritizes genre matching (+2.0 points) over mood matching (+1.0 point), creating a "genre trap" where users cannot escape their stated genre even when other preferences contradict it. For example, in our Adversarial #1 test, a user who explicitly requested "sad" mood with pop genre still received recommendations for happy and intense pop songs, because genre match alone (+2.0) outweighed the mood mismatch. This happens because the maximum possible numerical similarity score (0.70) is far lower than a genre match bonus, meaning a song with the right genre but wrong mood will always rank higher than a song with the right mood but wrong genre. This design bias particularly harms users who prioritize emotional vibe over genre category, forcing them into predictable, narrow recommendations.

---

## 7. Evaluation  

### User Profiles Tested

I tested five distinct user profiles to understand how the recommender handles different preference combinations:

1. Conflicting Energy/Mood (Adversarial #1): A pop fan who wants high energy (0.9) but sad mood (mood: sad, valence: 0.2). This tests whether the system can balance contradictory preferences.

2. Acoustic Extremes (Adversarial #2): A rock listener who wants both high acousticness (0.9) and high energy (0.85) with danceability (0.8). This tests whether the system recommends songs with physically opposing characteristics.

3. All Neutral Preferences (Edge Case #1): A lofi listener with chill mood but all numerical features set to 0.5 (moderate). This tests behavior when users have mood/genre preferences but no strong directional preferences.

4. Extreme Valence Mismatch (Edge Case #2): A pop fan with happy mood but valence of just 0.05 (extremely negative). This tests how the system handles emotionally contradictory internal preferences.

5. Minimal Preferences (Edge Case #3): A user who specifies only pop genre with no other preferences. This tests whether defaults fill in reasonably when most information is missing.

### Key Surprises From Testing

The most surprising finding was how completely genre and mood bonuses dominated the scoring, even when numerical features were severely mismatched. A song matching the user's genre could rank in the top 5 even if it disagreed on energy, valence, and acousticness. This suggests that categorical features (what kind of music, what feeling) matter far more than the sonic details (how energetic, how acoustic). I also expected that conflicting preferences would cause the system to struggle or produce confusing results, but instead it gracefully fell back to simpler heuristics: if mood doesn't match, ignore it and rely on genre. The system never crashed or produced nonsensical results.

### Comparing Profile Pairs

Comparing Adversarial #1 (pop + sad mood + high energy) against Edge Case #2 (pop + happy mood + low valence): The highest-ranked song for both profiles was Sunrise City (pop, happy) with score 2.475 versus 3.493. The difference of exactly 1.0 point is the mood bonus. Even though Adversarial #1 explicitly asked for sad mood, it got no mood match bonus (sad mood songs were not in the pop genre), while Edge Case #2 got the full +1.0 because happy mood matched. This reveals that categorical matches are binary and non-negotiable: either your mood is in the dataset for your genre, or you lose the entire bonus.

Comparing Edge Case #1 (all neutral with lofi + chill) against Edge Case #3 (genre only, pop): Edge Case #1 scored much higher overall (3.624 for top pick) versus Edge Case #3 (2.495 for top pick). The difference is that Edge Case #1 explicitly specified chill mood, triggering a +1.0 mood bonus on matching songs. Edge Case #3 got no mood bonus because mood was not specified. This shows that providing mood information is worth about 1.0 point or roughly 27% of the maximum possible score. It also demonstrates that users who specify minimal information are at a disadvantage: they miss out on the mood bonus entirely.

Comparing Adversarial #1 (pop + sad + high energy) against Adversarial #2 (rock + energetic + high acoustic): Despite both having high energy (0.9 and 0.85), they received entirely different recommendations. Adversarial #1 got pop songs and Adversarial #2 got rock songs. This makes sense because genre is worth +2.0 points, which is non-negotiable: once you commit to a genre, you stay there. Even though both profiles wanted high-energy music, they got genre-specific high-energy songs. The interesting detail is that Adversarial #2's top song (Storm Runner) scored 2.507 while Adversarial #1's top songs scored 2.47, suggesting similar matching quality but completely different song selection. Genre acts as a hard filter that overrides other preferences.

Comparing Edge Case #2 (pop + happy mood + extremely low valence) against Edge Case #1 (lofi + chill + all neutral): Edge Case #2 got Sunrise City as the top pick with a high score (3.493), while Edge Case #1 got Midnight Coding with an even higher score (3.624). Both are perfect genre-mood matches, but Edge Case #1 scored higher because the numerical features aligned better. The valence mismatch in Edge Case #2 (user wants 0.05 but Sunrise City has 0.84) cost about 0.13 points in similarity contribution, yet the top recommendation was still a pop + happy combo. This shows that mood matching is so valuable that it overcomes large numerical mismatches. A user can have internally contradictory preferences (happy mood + sad valence) and the system will still recommend based on the categorical mood, ignoring the numerical contradiction.

### Adversarial & Edge Case Testing

To validate robustness, the recommender was tested with five challenging user profiles designed to expose potential scoring issues:

### Test Results

#### Adversarial #1: Conflicting Energy/Mood (High Energy + Sad Mood)
This profile tests if the system can handle musically contradictory preferences (sad mood but energetic preference).

```
User Profile:
  Genre: POP
  Mood: SAD
  Energy: 0.90
  Valence: 0.20
  Acousticness: 0.50
  Danceability: 0.50

TOP 5 RECOMMENDATIONS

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

4. NIGHT DRIVE LOOP
   Artist: Neon Echo
   Genre: Synthwave | Mood: Moody
   Score: 0.539 
   Why: acceptable energy (+0.212) → acceptable tone (+0.142) → sonic character compatible (+0.108)

5. SOUL SERENADE
   Artist: Velvet Echo
   Genre: Soul | Mood: Sensual
   Score: 0.497 ★
   Why: acceptable energy (+0.188) → sonic character match (+0.142)
```

**Observation**: The system prioritized genre match and energy over mood mismatch, which is reasonable but highlights that mood conflicts were deprioritized. The system did not recommend any songs that matched the "sad" mood preference.

---

#### Adversarial #2: Acoustic Extremes (High Acoustic + High Energy)
This profile tests if the system can recommend songs that satisfy potentially conflicting acoustic preferences (high acousticness typically opposes high energy/danceability).

```
User Profile:
  Genre: ROCK
  Mood: ENERGETIC
  Energy: 0.85
  Acousticness: 0.90
  Valence: 0.70
  Danceability: 0.80

TOP 5 RECOMMENDATIONS

1. STORM RUNNER
   Artist: Voltline
   Genre: Rock | Mood: Intense
   Score: 2.507 ⭐⭐⭐
   Why: genre match (+2.0) → energy match (+0.235) → acceptable tone (+0.156) → danceability match (+0.086)

2. SOUL SERENADE
   Artist: Velvet Echo
   Genre: Soul | Mood: Sensual
   Score: 0.578 
   Why: acceptable energy (+0.200) → valence match (+0.196) → danceability match (+0.099)

3. REGGAE SUNSET
   Artist: Island Vibes
   Genre: Reggae | Mood: Groovy
   Score: 0.574 
   Why: acceptable energy (+0.175) → valence match (+0.184) → sonic character compatible (+0.117) → danceability match (+0.098)

4. ROOFTOP LIGHTS
   Artist: Indigo Parade
   Genre: Indie Pop | Mood: Happy
   Score: 0.571 
   Why: energy match (+0.228) → acceptable tone (+0.178) → danceability match (+0.098)

5. CROWN & FLOW
   Artist: Street Kings
   Genre: Hip-Hop | Mood: Confident
   Score: 0.567 
   Why: energy match (+0.242) → valence match (+0.198) → danceability match (+0.093)
```

**Observation**: The system heavily weighted genre match and energy, but no song in the catalog appears to match high acousticness (0.90) while also being highly energetic/danceable. The scoring doesn't fail—it gracefully falls back to energy/mood matches when conflicting preferences can't be fully satisfied.

---

#### Edge Case #1: All Neutral Preferences
This profile tests behavior when a user has mid-range values (0.5) for all numerical features—essentially no strong preference direction.

```
User Profile:
  Genre: LOFI
  Mood: CHILL
  Energy: 0.50
  Valence: 0.50
  Acousticness: 0.50
  Danceability: 0.50

TOP 5 RECOMMENDATIONS

1. MIDNIGHT CODING
   Artist: LoRoom
   Genre: Lofi | Mood: Chill
   Score: 3.624 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → energy match (+0.230) → valence match (+0.188) → sonic character compatible (+0.118) → danceability match (+0.088)

2. LIBRARY RAIN
   Artist: Paper Lanterns
   Genre: Lofi | Mood: Chill
   Score: 3.580 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → acceptable energy (+0.212) → valence match (+0.180) → danceability match (+0.092)

3. FOCUS FLOW
   Artist: LoRoom
   Genre: Lofi | Mood: Focused
   Score: 2.605 ⭐⭐⭐
   Why: genre match (+2.0) → energy match (+0.225) → valence match (+0.182) → sonic character compatible (+0.108) → danceability match (+0.090)

4. SPACEWALK THOUGHTS
   Artist: Orbit Bloom
   Genre: Ambient | Mood: Chill
   Score: 1.543 ⭐
   Why: mood match (+1.0) → acceptable energy (+0.195) → acceptable tone (+0.170) → danceability match (+0.091)

5. COUNTRY ROADS
   Artist: The Wanderers
   Genre: Country | Mood: Nostalgic
   Score: 0.631 
   Why: energy match (+0.245) → valence match (+0.196) → danceability match (+0.096)
```

**Observation**: Excellent performance here. Genre and mood matches dominate as expected, and numerical features provide meaningful secondary scoring. The system correctly identified tight genre+mood matches as top picks.

---

#### Edge Case #2: Extreme Valence Mismatch (Low Valence + Happy Mood)
This profile tests internal contradiction: the user wants happy music but has valence preference of 0.05 (extremely negative). Happy mood and low valence are semantically contradictory.

```
User Profile:
  Genre: POP
  Mood: HAPPY
  Valence: 0.05
  Energy: 0.70
  Acousticness: 0.30
  Danceability: 0.80

TOP 5 RECOMMENDATIONS

1. SUNRISE CITY
   Artist: Neon Echo
   Genre: Pop | Mood: Happy
   Score: 3.493 ⭐⭐⭐⭐
   Why: genre match (+2.0) → mood match (+1.0) → acceptable energy (+0.220) → sonic character compatible (+0.132) → danceability match (+0.099)

2. GYM HERO
   Artist: Max Pulse
   Genre: Pop | Mood: Intense
   Score: 2.453 ⭐⭐⭐
   Why: genre match (+2.0) → acceptable energy (+0.192) → sonic character compatible (+0.112) → danceability match (+0.092)

3. ROOFTOP LIGHTS
   Artist: Indigo Parade
   Genre: Indie Pop | Mood: Happy
   Score: 1.523 ⭐
   Why: mood match (+1.0) → energy match (+0.235) → sonic character match (+0.142) → danceability match (+0.098)

4. NIGHT DRIVE LOOP
   Artist: Neon Echo
   Genre: Synthwave | Mood: Moody
   Score: 0.581 
   Why: energy match (+0.237) → sonic character match (+0.138) → danceability match (+0.093)

5. SOUL SERENADE
   Artist: Velvet Echo
   Genre: Soul | Mood: Sensual
   Score: 0.530 
   Why: energy match (+0.238) → sonic character compatible (+0.128) → danceability match (+0.099)
```

**Observation**: The mood categorical bonus (+1.0) overcame the valence mismatch penalty, correctly recommending happy songs despite the contradictory valence preference. Genre match still dominates top picks.

---

#### Edge Case #3: Minimal Preferences (Genre Only)
This profile provides only one preference (genre: pop) with no explicit values for mood, energy, or other features. The system should use defaults for all numerical features (0.5).

```
User Profile:
  Genre: POP

TOP 5 RECOMMENDATIONS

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
   Why: energy match (+0.230) → valence match (+0.192) → sonic character compatible (+0.118) → danceability match (+0.088)

4. FOCUS FLOW
   Artist: LoRoom
   Genre: Lofi | Mood: Focused
   Score: 0.621 
   Why: energy match (+0.225) → valence match (+0.198) → sonic character compatible (+0.108) → danceability match (+0.090)

5. COUNTRY ROADS
   Artist: The Wanderers
   Genre: Country | Mood: Nostalgic
   Score: 0.620 
   Why: energy match (+0.245) → valence match (+0.184) → danceability match (+0.096)
```

**Observation**: Clean fallback behavior. Genre-matched songs rank significantly higher than others, and numerical defaults (0.5) provide baseline similarity scores without artificial bias.

---

### Key Findings

1. **Graceful Handling of Conflicts**: The system prioritizes categorical matches (genre, mood) over numerical conflicts, which is musically sensible. When preferences conflict (e.g., high energy + sad mood), the categorical match acts as an anchor.

2. **No Catastrophic Failures**: Even with extreme or contradictory preferences, the system produces reasonable recommendations—it doesn't crash or return nonsensical results.

3. **Genre is Dominant**: Genre matching (+2.0) has the highest impact, sometimes overshadowing mood or numerical preferences. This is appropriate for a music recommender but could be rebalanced if mood were equally important.

4. **Acoustic Preferences Are Hard to Satisfy**: The dataset may lack songs with very high acousticness AND high energy/danceability, so those preferences may be underserved.

5. **Defaults Handle Missing Preferences Well**: When users don't specify certain preferences, 0.5 defaults provide neutral scoring without obvious bias.

---

## 8. Future Work  

The next priority would be to fix the genre dominance problem. Right now, genre is worth twice as much as mood, which locks users into their genre. I would experiment with lowering the genre bonus from 2.0 to 1.5 and raising the mood bonus from 1.0 to 1.5, so both matter equally. I would also add diversity to the top 5 results. Currently, if all five top songs are the same genre, the list feels repetitive. A simple fix would be to penalize songs that are too similar to songs already recommended. I would also learn better default preferences from the dataset. Instead of defaulting all features to 0.5, I would compute the average energy, valence, and acousticness per genre, so users who only specify genre get better numerical defaults. Finally, I would expand the dataset to cover more genres, moods, and artists so recommendations feel less limited.  

---

## 9. Personal Reflection  

Building this recommender taught me that simple weighting decisions have huge consequences. The choice to make genre worth 2.0 points instead of 1.5 completely changes the behavior of the entire system. It was surprising how robust the system is to bad input. Even when I gave it contradictory preferences like happy mood plus sad valence, it did not crash. Instead, it just picked what it thought was most important (the categorical mood) and ignored the conflict. I also learned that defaults matter. When I defaulted missing features to 0.5, it accidentally penalized users who gave minimal information. This made me realize that real recommender systems need to think carefully about what happens when data is missing. Before this project, I thought music recommendation was mostly about finding songs that sound similar. But this work showed me that it is more about understanding what a user is asking for and then picking reasonable tradeoffs when preferences conflict. Every time I use Spotify or Apple Music now, I wonder what weights and rules are behind the recommendations.  
