import os
import pickle
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
MOVIES_PATH = APP_DIR / "movies_dict.pkl"
SIMILARITY_PATH = APP_DIR / "similarity.pkl"
TMDB_API_BASE = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"


def load_artifacts():
    """Load the precomputed movie metadata and similarity matrix."""
    missing = [path.name for path in (MOVIES_PATH, SIMILARITY_PATH) if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing recommender artifact(s): "
            + ", ".join(missing)
            + ". See the README for setup instructions."
        )

    with MOVIES_PATH.open("rb") as movies_file:
        movie_records = pickle.load(movies_file)
    with SIMILARITY_PATH.open("rb") as similarity_file:
        similarity_matrix = pickle.load(similarity_file)

    movie_frame = pd.DataFrame(movie_records)
    if "title" not in movie_frame or "id" not in movie_frame:
        raise ValueError("movies_dict.pkl must contain movie records with 'title' and 'id'.")
    if len(similarity_matrix) != len(movie_frame):
        raise ValueError(
            "The similarity matrix and movie metadata have different lengths. "
            "Regenerate both artifacts from the same dataset."
        )
    return movie_frame, similarity_matrix


def fetch_poster(movie_id):
    """Return a TMDB poster URL, or None when no token or poster is available."""
    token = os.getenv("TMDB_API_READ_ACCESS_TOKEN")
    if not token:
        return None

    response = requests.get(
        f"{TMDB_API_BASE}/movie/{movie_id}",
        params={"language": "en-US"},
        headers={"Authorization": f"Bearer {token}", "accept": "application/json"},
        timeout=10,
    )
    response.raise_for_status()
    poster_path = response.json().get("poster_path")
    return f"{TMDB_IMAGE_BASE}{poster_path}" if poster_path else None


def recommend(movie_title, movie_frame, similarity_matrix, limit=5):
    """Return the highest-scoring movie records, excluding the selected movie."""
    matches = movie_frame.index[movie_frame["title"] == movie_title].tolist()
    if not matches:
        raise ValueError(f"Movie not found: {movie_title}")

    movie_index = matches[0]
    scores = similarity_matrix[movie_index]
    ranked_indices = sorted(
        enumerate(scores), key=lambda item: item[1], reverse=True
    )
    ranked_indices = [index for index, _ in ranked_indices if index != movie_index][:limit]
    return movie_frame.iloc[ranked_indices]


st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")
st.title("Movie Recommender")
st.caption("Explore recommendations ranked by precomputed content similarity.")

try:
    movies, similarity = load_artifacts()
except (OSError, ValueError, pickle.UnpicklingError) as error:
    st.error(str(error))
    st.stop()

selected_title = st.selectbox("Choose a movie", movies["title"].dropna().tolist())

if st.button("Recommend", type="primary"):
    try:
        recommendations = recommend(selected_title, movies, similarity)
    except (ValueError, IndexError, TypeError) as error:
        st.error(f"Could not create recommendations: {error}")
        st.stop()

    columns = st.columns(min(5, len(recommendations)))
    for column, (_, movie) in zip(columns, recommendations.iterrows()):
        with column:
            st.subheader(str(movie["title"]))
            try:
                poster_url = fetch_poster(movie["id"])
            except requests.RequestException:
                poster_url = None
            if poster_url:
                st.image(poster_url)
            else:
                st.caption(
                    "Poster unavailable. Set TMDB_API_READ_ACCESS_TOKEN to enable posters."
                )
