import os
import zipfile
import urllib.request
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = "ml-100k"
DATA_URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"
ZIP_FILE = "ml-100k.zip"

# Globals to hold the data
user_item_matrix = None
user_similarity_df = None
movies_df = None
global_popularity = None

def download_and_extract_data():
    if not os.path.exists(DATA_DIR):
        print("Downloading MovieLens 100K dataset...")
        urllib.request.urlretrieve(DATA_URL, ZIP_FILE)
        print("Extracting dataset...")
        with zipfile.ZipFile(ZIP_FILE, 'r') as zip_ref:
            zip_ref.extractall(".")
        print("Dataset ready.")

def prepare_data():
    global user_item_matrix, user_similarity_df, movies_df, global_popularity
    
    # Load movies
    m_cols = ['movie_id', 'title', 'release_date', 'video_release_date', 'imdb_url']
    movies_df = pd.read_csv(f'{DATA_DIR}/u.item', sep='|', names=m_cols, usecols=range(5), encoding='latin-1')
    
    # Load ratings
    r_cols = ['user_id', 'movie_id', 'rating', 'timestamp']
    ratings_df = pd.read_csv(f'{DATA_DIR}/u.data', sep='\t', names=r_cols, encoding='latin-1')
    
    # Calculate global popularity (top 5 most rated movies globally)
    movie_counts = ratings_df.groupby('movie_id').size().reset_index(name='count')
    top_popular_ids = movie_counts.sort_values(by='count', ascending=False).head(5)['movie_id']
    global_popularity = movies_df[movies_df['movie_id'].isin(top_popular_ids)]['title'].tolist()
    
    # Create user-item matrix
    user_item_matrix = ratings_df.pivot(index='user_id', columns='movie_id', values='rating')
    
    # Fill NaNs with 0 for similarity calculation
    matrix_filled = user_item_matrix.fillna(0)
    
    # Calculate cosine similarity between users
    user_similarity = cosine_similarity(matrix_filled)
    user_similarity_df = pd.DataFrame(user_similarity, index=user_item_matrix.index, columns=user_item_matrix.index)

@app.on_event("startup")
async def startup_event():
    download_and_extract_data()
    prepare_data()

@app.get("/api/recommendations/{user_id}")
async def get_recommendations(user_id: int):
    # Validate user
    if user_id not in user_item_matrix.index:
        raise HTTPException(status_code=404, detail="User not found. Valid IDs: 1-943.")
        
    # Get unseen movies for the user
    user_ratings = user_item_matrix.loc[user_id]
    unseen_movies = user_ratings[user_ratings.isna()].index
    
    # Get similar users
    similar_users = user_similarity_df[user_id].drop(user_id)
    
    recommendations = []
    
    # Iterate over unseen movies to predict rating based on top similar users
    top_similar_users = similar_users.sort_values(ascending=False).head(50) # Use top 50 similar users
    
    for movie_id in unseen_movies:
        # Get ratings for this movie from top similar users
        ratings_for_movie = user_item_matrix.loc[top_similar_users.index, movie_id].dropna()
        
        if len(ratings_for_movie) > 0:
            # Explainability: Calculate average rating among similar users who rated this movie
            avg_rating = ratings_for_movie.mean()
            
            # Predict rating using weighted sum (similarity * rating)
            similarities = top_similar_users.loc[ratings_for_movie.index]
            predicted_rating = np.dot(similarities, ratings_for_movie) / similarities.sum() if similarities.sum() > 0 else 0
            
            title = movies_df[movies_df['movie_id'] == movie_id]['title'].values[0]
            
            recommendations.append({
                'movie_id': movie_id,
                'title': title,
                'predicted_rating': predicted_rating,
                'avg_rating_by_similar': avg_rating
            })
            
    # Sort and take top 5
    recommendations.sort(key=lambda x: x['predicted_rating'], reverse=True)
    top_recommendations = recommendations[:5]
    
    # Format the output to include explanations
    formatted_recommendations = []
    for rec in top_recommendations:
        avg_rating = round(rec['avg_rating_by_similar'], 1)
        formatted_recommendations.append({
            "title": rec["title"],
            "explanation": f"Recommended because users similar to you rated this {avg_rating} on average."
        })
        
    return {
        "personalized": formatted_recommendations,
        "popularity_baseline": global_popularity
    }

# Serve static files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
