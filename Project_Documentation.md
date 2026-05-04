# Movie Recommender System - Project Documentation

## 1. Introduction
The Movie Recommender System is a web-based application designed to provide personalized movie recommendations to users. With the vast number of movies available today, users often experience choice overload. This system addresses that by analyzing a user's past ratings and suggesting movies they are likely to enjoy. The application also provides a global popularity baseline to show users how their personalized recommendations compare to general trends.

## 2. Problem Statement
In the modern digital era, the abundance of content makes it difficult for users to find movies that align with their personal tastes. Without an intelligent filtering mechanism, users can spend more time searching for a movie than actually watching one. There is a need for a system that can accurately predict user preferences and present tailored recommendations, along with understandable explanations to build trust in the suggestions.

## 3. Objective
The primary objectives of this project are:
- To build a recommendation engine that utilizes User-Based Collaborative Filtering to predict movie ratings for individual users.
- To use a real-world dataset (MovieLens 100K) to ensure the system is robust and handles authentic data scenarios.
- To provide transparent explanations for the recommendations (e.g., showing the average rating by similar users).
- To present a clear, side-by-side user interface that contrasts personalized recommendations with a baseline of globally popular movies.

## 4. Requirements
**Functional Requirements:**
- The system must accept a User ID as input.
- The system must return top personalized movie recommendations.
- The system must display the top globally popular movies as a baseline.
- The system should explain why a movie was recommended.

**Technical Requirements:**
- **Language:** Python 3.x
- **Backend Framework:** FastAPI, Uvicorn
- **Data Processing:** Pandas, NumPy, Scikit-learn
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Dataset:** MovieLens 100K

## 5. System Design
The system architecture follows a client-server model:

- **Backend Architecture (FastAPI):**
  - **Data Ingestion:** On startup, the server automatically downloads and extracts the MovieLens 100K dataset if it's not present.
  - **Data Processing:** It loads the movie and rating data into Pandas DataFrames. A User-Item matrix is generated, and a Cosine Similarity matrix is calculated between all users.
  - **Recommendation Engine:** When a request is made for a specific user, the system identifies the top 50 most similar users. It then looks at movies the current user hasn't seen, predicts ratings based on a weighted sum of similar users' ratings, and selects the top 5 highest predicted movies.
  - **API Endpoints:**
    - `GET /`: Serves the static `index.html` frontend.
    - `GET /api/recommendations/{user_id}`: Returns the personalized recommendations and the popularity baseline in JSON format.

- **Frontend Architecture (Static HTML/JS):**
  - A clean, responsive user interface built with HTML and styled with CSS.
  - JavaScript is used to handle form submissions, make asynchronous API calls using `fetch`, and dynamically render the results into two columns: "Personalized For You" and "Global Popularity Baseline".

## 6. Results
The system successfully processes the MovieLens 100K dataset (containing 100,000 ratings from 943 users on over 1,600 movies). The API endpoint computes recommendations in real-time, leveraging the pre-calculated user similarity matrix for performance. The frontend correctly displays the recommended movies along with an explainable metric (e.g., "Recommended because users similar to you rated this 4.2 on average"), alongside the top 5 most rated movies globally.

## 7. Conclusion
The Movie Recommender System effectively demonstrates the power of collaborative filtering in mitigating choice overload for users. By providing both personalized suggestions and a global baseline, the application caters to both niche tastes and mainstream trends. The inclusion of recommendation explanations significantly enhances the user experience, making the system's decisions transparent and trustworthy.
