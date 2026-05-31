import json
import math
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


HOST = "localhost"
PORT = 8001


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
        "title": "The Lord of the Rings: The Fellowship of the Ring",
        "genres": ["fantasy", "adventure"],
        "rating": 8.9,
        "description": "A group begins a dangerous journey through a magical world to destroy a powerful ring.",
        "keywords": ["magic", "ring", "quest", "friendship", "fantasy"],
    },
    {
        "title": "The Chronicles of Narnia",
        "genres": ["fantasy", "adventure"],
        "rating": 6.9,
        "description": "Children enter a magical land filled with wonder, danger, courage, and prophecy.",
        "keywords": ["magic", "children", "kingdom", "adventure", "fantasy"],
    },
    {
        "title": "Doctor Strange",
        "genres": ["fantasy", "action", "adventure"],
        "rating": 7.5,
        "description": "A surgeon learns mystical arts and protects reality using magic and courage.",
        "keywords": ["magic", "mystic", "hero", "reality", "fantasy"],
    },
    {
        "title": "Fantastic Beasts and Where to Find Them",
        "genres": ["fantasy", "adventure"],
        "rating": 7.2,
        "description": "A wizard studies magical creatures while trouble grows in the hidden magic world.",
        "keywords": ["magic", "wizard", "creatures", "fantasy", "adventure"],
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


def recommend_movies(selected_title, preferred_genre="any", mood_keyword="", top_n=6):
    selected_movie = next(
        (movie for movie in movies if movie["title"].lower() == selected_title.lower()),
        None,
    )

    if selected_movie is None:
        return {
            "error": "Movie not found",
            "recommendations": [],
        }

    documents = [movie_text(movie) for movie in movies]
    vocabulary = build_vocabulary(documents + [mood_keyword])
    user_profile_text = movie_text(selected_movie)

    if preferred_genre != "any":
        user_profile_text += " " + preferred_genre

    if mood_keyword:
        user_profile_text += " " + mood_keyword

    user_vector = vectorize(user_profile_text, vocabulary)
    mood_tokens = set(tokenize(mood_keyword))
    recommendations = []

    for movie in movies:
        if movie["title"] == selected_movie["title"]:
            continue

        movie_vector = vectorize(movie_text(movie), vocabulary)
        similarity = cosine_similarity(user_vector, movie_vector)
        genre_bonus = 0.25 if preferred_genre != "any" and preferred_genre in movie["genres"] else 0
        movie_tokens = set(tokenize(movie_text(movie)))
        keyword_matches = len(mood_tokens.intersection(movie_tokens))
        keyword_bonus = min(keyword_matches * 0.08, 0.24)
        final_score = min(similarity + genre_bonus + keyword_bonus, 1)

        recommendations.append(
            {
                "title": movie["title"],
                "genres": movie["genres"],
                "rating": movie["rating"],
                "description": movie["description"],
                "similarity": round(similarity, 4),
                "genreBonus": round(genre_bonus, 4),
                "keywordBonus": round(keyword_bonus, 4),
                "finalScore": round(final_score, 4),
            }
        )

    recommendations.sort(
        key=lambda movie: (movie["finalScore"], movie["rating"]),
        reverse=True,
    )
    recommendations = recommendations[:top_n]
    return {
        "selectedMovie": selected_movie["title"],
        "similarityMetric": "Cosine Similarity",
        "vectorization": "Bag-of-Words",
        "topCategory": recommendations[0]["genres"][0],
        "recommendations": recommendations,
    }


class MovieRecommendationHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ["/", "/index.html"]:
            self.send_file("movie_recommender_ui.html", "text/html")
            return

        if self.path == "/api/movies":
            self.send_json(
                {
                    "movies": [
                        {
                            "title": movie["title"],
                            "genres": movie["genres"],
                            "rating": movie["rating"],
                        }
                        for movie in movies
                    ]
                }
            )
            return

        self.send_error(404, "Not found")

    def do_POST(self):
        if self.path != "/api/recommend":
            self.send_error(404, "API not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        request_body = self.rfile.read(content_length)

        try:
            data = json.loads(request_body)
            selected_title = data.get("selectedTitle", "")
            preferred_genre = data.get("preferredGenre", "any")
            mood_keyword = data.get("moodKeyword", "")
            response = recommend_movies(selected_title, preferred_genre, mood_keyword)
            self.send_json(response)
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON"}, status=400)

    def send_file(self, filename, content_type):
        file_path = Path(__file__).with_name(filename)

        if not file_path.exists():
            self.send_error(404, "File not found")
            return

        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, data, status=200):
        content = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format, *args):
        return


def run_server():
    server = HTTPServer((HOST, PORT), MovieRecommendationHandler)
    print(f"Movie recommender web app running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
