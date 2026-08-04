"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs


def display_recommendations(user_prefs: dict, songs: list, title: str) -> None:
    """Display recommendations for a user profile."""
    recommendations = recommend_songs(user_prefs, songs, k=5)

    # Format and display recommendations with clean layout
    print("\n" + "=" * 70)
    print(f"🎵 {title}")
    print("=" * 70)

    print(f"\nUser Profile:")
    for key, value in user_prefs.items():
        if isinstance(value, float):
            print(f"  {key.replace('_', ' ').title()}: {value:.2f}")
        else:
            print(f"  {key.replace('_', ' ').title()}: {str(value).upper()}")

    print(f"\n{'-' * 70}")
    print(f"TOP {len(recommendations)} RECOMMENDATIONS")
    print(f"{'-' * 70}\n")

    for idx, rec in enumerate(recommendations, 1):
        song, score, explanation = rec

        # Visual score indicator (stars based on score)
        stars = int(score / 0.8)  # Rough conversion to stars (4+ = excellent)
        star_display = "⭐" * min(stars, 5) if score > 0.5 else "★"

        # Format the output
        print(f"{idx}. {song['title'].upper()}")
        print(f"   Artist: {song['artist']}")
        print(f"   Genre: {song['genre'].title()} | Mood: {song['mood'].title()}")
        print(f"   Score: {score:.3f} {star_display}")
        print(f"   Why: {explanation}")
        print()

    print("=" * 70)


def main() -> None:
    songs = load_songs("data/songs.csv")

    # Test Profile 1: Conflicting Energy/Mood (high energy but sad mood)
    profile_1 = {
        "genre": "pop",
        "mood": "sad",
        "energy": 0.9,
        "valence": 0.2,
        "acousticness": 0.5,
        "danceability": 0.5
    }
    display_recommendations(profile_1, songs, "ADVERSARIAL #1: Conflicting Energy/Mood (High Energy + Sad Mood)")

    # Test Profile 2: Acoustic Extremes (high acoustic + high energy/danceability)
    profile_2 = {
        "genre": "rock",
        "mood": "energetic",
        "energy": 0.85,
        "acousticness": 0.9,
        "valence": 0.7,
        "danceability": 0.8
    }
    display_recommendations(profile_2, songs, "ADVERSARIAL #2: Acoustic Extremes (High Acoustic + High Energy)")

    # Test Profile 3: All Neutral (no strong preferences)
    profile_3 = {
        "genre": "lofi",
        "mood": "chill",
        "energy": 0.5,
        "valence": 0.5,
        "acousticness": 0.5,
        "danceability": 0.5
    }
    display_recommendations(profile_3, songs, "EDGE CASE #1: All Neutral Preferences")

    # Test Profile 4: Extreme Valence Mismatch (very low valence + happy mood)
    profile_4 = {
        "genre": "pop",
        "mood": "happy",
        "valence": 0.05,
        "energy": 0.7,
        "acousticness": 0.3,
        "danceability": 0.8
    }
    display_recommendations(profile_4, songs, "EDGE CASE #2: Extreme Valence Mismatch (Low Valence + Happy Mood)")

    # Test Profile 5: Minimal Preferences (only genre)
    profile_5 = {
        "genre": "pop"
    }
    display_recommendations(profile_5, songs, "EDGE CASE #3: Minimal Preferences (Genre Only)")


if __name__ == "__main__":
    main()
