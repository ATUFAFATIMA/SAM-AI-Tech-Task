import math
import re


movies = [
    {
        "title": "Interstellar",
        "genres": ["sci-fi", "adventure", "drama"],
        "rating": 8.7,
        "description": "A team travels through space and time to save humanity and protect family bonds.",
        "keywords": ["space", "time", "future", "family", "science"],
    },
    {
        "title": "Inception",
        "genres": ["sci-fi", "thriller", "action"],
        "rating": 8.8,
        "description": "A skilled thief enters dreams to plant an idea inside a target's mind.",
        "keywords": ["dream", "mind", "heist", "action", "mystery"],
    },
    {
        "title": "The Dark Knight",
        "genres": ["action", "crime", "thriller"],
        "rating": 9.0,
        "description": "A hero faces a criminal mastermind who creates chaos in the city.",
        "keywords": ["hero", "crime", "justice", "chaos", "city"],
    },
    {
        "title": "Toy Story",
        "genres": ["animation", "comedy", "adventure"],
        "rating": 8.3,
        "description": "Toys come alive and learn about friendship, loyalty, and teamwork.",
        "keywords": ["friendship", "toys", "fun", "teamwork", "family"],
    },
    {
        "title": "3 Idiots",
        "genres": ["comedy", "drama"],
        "rating": 8.4,
        "description": "Three friends challenge pressure, education rules, and career expectations.",
        "keywords": ["college", "friendship", "study", "career", "comedy"],
    },
    {
        "title": "The Shawshank Redemption",
        "genres": ["drama"],
        "rating": 9.3,
        "description": "A prisoner keeps hope alive while building friendship and planning freedom.",
        "keywords": ["hope", "prison", "friendship", "freedom", "life"],
    },
    {
        "title": "Titanic",
        "genres": ["romance", "drama"],
        "rating": 7.9,
        "description": "A love story grows during a tragic journey across the ocean.",
        "keywords": ["love", "ship", "romance", "tragedy", "ocean"],
    },
    {
        "title": "Avengers: Endgame",
        "genres": ["action", "sci-fi", "adventure"],
        "rating": 8.4,
        "description": "Superheroes unite for a final battle to restore the universe.",
        "keywords": ["superhero", "battle", "team", "space", "universe"],
    },
    {
        "title": "Harry Potter and the Sorcerer's Stone",
        "genres": ["fantasy", "adventure"],
        "rating": 7.6,
        "description": "A young boy discovers magic, friendship, and a hidden world.",
        "keywords": ["magic", "school", "friendship", "wizard", "fantasy"],
    },
    {
        "title": "Parasite",
        "genres": ["drama", "thriller"],
        "rating": 8.5,
        "description": "A poor family enters a rich household and secrets create tension.",
        "keywords": ["family", "class", "secret", "tension", "society"],
    },
    {
        "title": "Spider-Man: Into the Spider-Verse",
        "genres": ["animation", "action", "adventure"],
        "rating": 8.4,
        "description": "A new hero learns courage with help from heroes across different worlds.",
        "keywords": ["hero", "animation", "courage", "multiverse", "fun"],
    },
    {
        "title": "La La Land",
        "genres": ["romance", "drama", "comedy"],
        "rating": 8.0,
        "description": "Two artists fall in love while chasing dreams in music and cinema.",
        "keywords": ["love", "music", "dream", "career", "romance"],
    },
]


def tokenize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    return text.split()


def movie_text(movie):
    return " ".join(
        [
            movie["title"],
            " ".join(movie["genres"]),
            movie["description"],
            " ".join(movie["keywords"]),
        ]
    )


def build_vocabulary(documents):
    vocabulary = set()

    for document in documents:
        vocabulary.update(tokenize(document))

    return sorted(vocabulary)


def vectorize(text, vocabulary):
    tokens = tokenize(text)
    return [tokens.count(word) for word in vocabulary]


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


def recommend_movies(selected_title, preferred_genre="any", mood_keyword="", top_n=5):
    selected_movie = next(
        (movie for movie in movies if movie["title"].lower() == selected_title.lower()),
        None,
    )

    if selected_movie is None:
        return []

    documents = [movie_text(movie) for movie in movies]
    vocabulary = build_vocabulary(documents + [mood_keyword])

    user_profile_text = movie_text(selected_movie)

    if preferred_genre != "any":
        user_profile_text += " " + preferred_genre

    if mood_keyword:
        user_profile_text += " " + mood_keyword

    user_vector = vectorize(user_profile_text, vocabulary)
    recommendations = []

    for movie in movies:
        if movie["title"] == selected_movie["title"]:
            continue

        movie_vector = vectorize(movie_text(movie), vocabulary)
        similarity = cosine_similarity(user_vector, movie_vector)
        genre_bonus = 0.08 if preferred_genre in movie["genres"] else 0
        final_score = min(similarity + genre_bonus, 1)

        recommendations.append(
            {
                "title": movie["title"],
                "genres": movie["genres"],
                "rating": movie["rating"],
                "similarity": similarity,
                "final_score": final_score,
            }
        )

    recommendations.sort(
        key=lambda movie: (movie["final_score"], movie["rating"]),
        reverse=True,
    )

    return recommendations[:top_n]


def show_movies():
    print("\nAvailable Movies:")
    for index, movie in enumerate(movies, start=1):
        print(f"{index}. {movie['title']}")


def run_recommender():
    print("=" * 60)
    print("Movie Recommendation System")
    print("Content-Based Filtering using Vectorization and Cosine Similarity")
    print("=" * 60)

    show_movies()

    selected_title = input("\nEnter a movie you like: ").strip()
    preferred_genre = input("Enter preferred genre or type 'any': ").strip().lower()
    mood_keyword = input("Enter mood/keyword, example space or friendship: ").strip()

    if not preferred_genre:
        preferred_genre = "any"

    results = recommend_movies(selected_title, preferred_genre, mood_keyword)

    if not results:
        print("\nMovie not found. Please check the spelling and try again.")
        return

    average_score = sum(movie["final_score"] for movie in results) / len(results)

    print("\nRecommended Movies:")
    print("-" * 60)

    for index, movie in enumerate(results, start=1):
        genres = ", ".join(movie["genres"])
        similarity_percent = round(movie["similarity"] * 100, 2)
        final_percent = round(movie["final_score"] * 100, 2)

        print(f"{index}. {movie['title']}")
        print(f"   Genres: {genres}")
        print(f"   Rating: {movie['rating']}/10")
        print(f"   Similarity Score: {similarity_percent}%")
        print(f"   Final Match Score: {final_percent}%")
        print()

    print("Evaluation:")
    print(f"Average Match Score: {round(average_score * 100, 2)}%")
    print("Similarity Metric Used: Cosine Similarity")


if __name__ == "__main__":
    run_recommender()
