from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import csv

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        # TODO: Implement recommendation logic
        return self.songs[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        # TODO: Implement explanation logic
        return "Explanation placeholder"

def load_songs(csv_path: str) -> List[Dict]:
    """Load songs from CSV and convert numerical values to appropriate types.

    Args:
        csv_path: Path to the CSV file (e.g., 'data/songs.csv')

    Returns:
        List of dictionaries with song data (id, title, artist, genre, mood, energy, etc.)
    """
    songs = []
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                song = {
                    'id': int(row['id']),
                    'title': row['title'],
                    'artist': row['artist'],
                    'genre': row['genre'],
                    'mood': row['mood'],
                    'energy': float(row['energy']),
                    'tempo_bpm': int(float(row['tempo_bpm'])),  # Parse as float then convert to int
                    'valence': float(row['valence']),
                    'danceability': float(row['danceability']),
                    'acousticness': float(row['acousticness'])
                }
                songs.append(song)
        print(f"✓ Loaded {len(songs)} songs from {csv_path}")
        return songs
    except FileNotFoundError:
        print(f"✗ Error: File '{csv_path}' not found.")
        return []
    except KeyError as e:
        print(f"✗ Error: Missing column {e} in CSV file.")
        return []
    except ValueError as e:
        print(f"✗ Error: Invalid data type in CSV: {e}")
        return []

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score a single song and return score with reasons using distance-based filtering.

    Scoring Rules (Algorithm Recipe):
    - Genre match: +2.0 points
    - Mood match: +1.0 point
    - Energy similarity: weight 0.25
    - Valence similarity: weight 0.20
    - Acousticness similarity: weight 0.15
    - Danceability similarity: weight 0.10

    Similarity = 1 - |user_preference - song_feature|

    Args:
        user_prefs: Dict with keys like "genre", "mood", "energy", "valence", etc.
                    (Supports both naming conventions: "genre"/"favorite_genre", etc.)
        song: Dict with song features from load_songs()

    Returns:
        Tuple of (total_score: float, reasons: List[str])
        Example: (3.667, ["genre match (+2.0)", "mood match (+1.0)", "energy similarity (+0.245)"])
    """
    reasons = []
    categorical_bonus = 0.0
    numerical_score = 0.0

    # Helper function to safely get numerical values with fallback keys
    def get_numerical_pref(key1: str, key2: str, default: float = 0.5) -> float:
        """Get numerical preference value, trying key1 first, then key2, then default."""
        val = user_prefs.get(key1) or user_prefs.get(key2)
        if val is not None:
            return float(val)
        return default

    # Helper function to safely get categorical values with fallback keys
    def get_categorical_pref(key1: str, key2: str) -> Optional[str]:
        """Get categorical preference value, trying key1 first, then key2."""
        val = user_prefs.get(key1) or user_prefs.get(key2)
        return val if val else None

    # ===== CATEGORICAL BONUSES =====

    # Genre Match: +2.0 points
    user_genre = get_categorical_pref("genre", "favorite_genre")
    if user_genre and song.get("genre", "").lower() == user_genre.lower():
        categorical_bonus += 2.0
        reasons.append("genre match (+2.0)")

    # Mood Match: +1.0 point
    user_mood = get_categorical_pref("mood", "favorite_mood")
    if user_mood and song.get("mood", "").lower() == user_mood.lower():
        categorical_bonus += 1.0
        reasons.append("mood match (+1.0)")

    # ===== NUMERICAL SIMILARITY (Distance-Based) =====
    # Formula: similarity = 1 - |user_preference - song_feature|
    # Weighted contribution = weight × similarity

    # Energy (weight: 0.25)
    user_energy = get_numerical_pref("energy", "target_energy", 0.5)
    song_energy = float(song.get("energy", 0.5))
    energy_similarity = 1.0 - abs(user_energy - song_energy)
    energy_contribution = 0.25 * energy_similarity
    numerical_score += energy_contribution
    if energy_similarity >= 0.90:
        reasons.append(f"energy match (+{energy_contribution:.3f})")
    elif energy_similarity >= 0.70:
        reasons.append(f"acceptable energy (+{energy_contribution:.3f})")

    # Valence (weight: 0.20)
    user_valence = get_numerical_pref("valence", "preferred_valence", 0.6)
    song_valence = float(song.get("valence", 0.6))
    valence_similarity = 1.0 - abs(user_valence - song_valence)
    valence_contribution = 0.20 * valence_similarity
    numerical_score += valence_contribution
    if valence_similarity >= 0.90:
        reasons.append(f"valence match (+{valence_contribution:.3f})")
    elif valence_similarity >= 0.70:
        reasons.append(f"acceptable tone (+{valence_contribution:.3f})")

    # Acousticness (weight: 0.15)
    user_acousticness = get_numerical_pref("acousticness", "preferred_acousticness", 0.5)
    song_acousticness = float(song.get("acousticness", 0.5))
    acousticness_similarity = 1.0 - abs(user_acousticness - song_acousticness)
    acousticness_contribution = 0.15 * acousticness_similarity
    numerical_score += acousticness_contribution
    if acousticness_similarity >= 0.90:
        reasons.append(f"sonic character match (+{acousticness_contribution:.3f})")
    elif acousticness_similarity >= 0.70:
        reasons.append(f"sonic character compatible (+{acousticness_contribution:.3f})")

    # Danceability (weight: 0.10)
    user_danceability = get_numerical_pref("danceability", "preferred_danceability", 0.5)
    song_danceability = float(song.get("danceability", 0.5))
    danceability_similarity = 1.0 - abs(user_danceability - song_danceability)
    danceability_contribution = 0.10 * danceability_similarity
    numerical_score += danceability_contribution
    if danceability_similarity >= 0.85:
        reasons.append(f"danceability match (+{danceability_contribution:.3f})")

    # ===== TOTAL SCORE =====
    total_score = categorical_bonus + numerical_score

    # If no strong matches, add a fallback reason
    if not reasons:
        reasons.append(f"marginal match (+{total_score:.3f})")

    return (total_score, reasons)

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Score all songs and return top-K recommendations with explanations.

    Algorithm:
    1. Score each song using score_song()
    2. Sort by score (highest first), with title as tiebreaker
    3. Return top-K recommendations with combined explanation

    Args:
        user_prefs: User preference dictionary (e.g., {"genre": "lofi", "mood": "chill", "energy": 0.4})
        songs: List of song dictionaries from load_songs()
        k: Number of top recommendations to return (default: 5)

    Returns:
        List of (song_dict, score, explanation) tuples, sorted by score descending.
        Example: [
            ({...song1...}, 3.667, "genre match (+2.0) → mood match (+1.0) → energy match (+0.245)"),
            ({...song2...}, 3.523, "genre match (+2.0) → mood match (+1.0) → ..."),
        ]
    """
    # Score all songs using list comprehension + tuple unpacking
    scored_songs = [
        (song, *score_song(user_prefs, song))
        for song in songs
    ]

    # Sort by score (descending), with title as tiebreaker for stable ordering
    ranked = sorted(scored_songs, key=lambda x: (-x[1], x[0]['title']))

    # Format top-K recommendations: combine reasons into a readable explanation
    recommendations = [
        (song, score, " → ".join(reasons))
        for song, score, reasons in ranked[:k]
    ]

    return recommendations
