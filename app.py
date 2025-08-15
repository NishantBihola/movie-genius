import streamlit as st
import pandas as pd
import numpy as np
import pickle
import os
import requests

# -----------------------------
# Step 1: Create model folder and pickle files if missing
# -----------------------------
os.makedirs('model', exist_ok=True)

# Sample movies DataFrame
if not os.path.exists('model/movie_list.pkl'):
    movies_df = pd.DataFrame({
        'movie_id': [550, 299536, 497, 680, 155],
        'title': ['Fight Club', 'Avengers: Infinity War', 'The Dark Knight', 'Pulp Fiction', 'The Dark Knight Rises']
    })
    pickle.dump(movies_df, open('model/movie_list.pkl', 'wb'))

# Sample similarity matrix
if not os.path.exists('model/similarity.pkl'):
    similarity = np.random.rand(5,5)
    pickle.dump(similarity, open('model/similarity.pkl', 'wb'))

# -----------------------------
# Step 2: Load pickles
# -----------------------------
movies = pickle.load(open('model/movie_list.pkl', 'rb'))
similarity = pickle.load(open('model/similarity.pkl', 'rb'))

# -----------------------------
# Step 3: Function to fetch movie poster from TMDB
# -----------------------------
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
        data = requests.get(url).json()
        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
    except:
        pass
    # fallback if poster not found
    return "https://via.placeholder.com/200x300?text=No+Image"

# -----------------------------
# Step 4: Recommendation function
# -----------------------------
def recommend(movie, top_n=5):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    
    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances[1:top_n+1]:  # top N recommendations
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))

    return recommended_movie_names, recommended_movie_posters

# -----------------------------
# Step 5: Streamlit UI
# -----------------------------
st.header("🎬 Movie Recommender System")

selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movies['title'].values
)

if st.button("Show Recommendation"):
    recommended_names, recommended_posters = recommend(selected_movie)
    
    # dynamically create columns based on available recommendations
    cols = st.columns(len(recommended_names))
    for i, col in enumerate(cols):
        col.text(recommended_names[i])
        col.image(recommended_posters[i], use_container_width=True)
