"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv")

    # Starter example profile
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8}

    recommendations = recommend_songs(user_prefs, songs, k=5)

    # Format and display recommendations with clean layout
    print("\n" + "=" * 70)
    print("🎵 MUSIC RECOMMENDER RESULTS")
    print("=" * 70)

    print(f"\nUser Profile:")
    print(f"  Genre: {user_prefs.get('genre', 'any').upper()}")
    print(f"  Mood: {user_prefs.get('mood', 'any').upper()}")
    print(f"  Energy Level: {user_prefs.get('energy', 0.5):.1f}/1.0")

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


if __name__ == "__main__":
    main()
