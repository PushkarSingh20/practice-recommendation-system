from flask import Flask, render_template, request
import pickle
import numpy as np
import os

# --- Basic Setup ---
# Get the absolute path for the directory where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Load Data Files ---
# Use a try-except block to handle potential FileNotFoundError
try:
    popular_df = pickle.load(open(os.path.join(BASE_DIR, 'models/popular.pkl'), 'rb'))
    pt = pickle.load(open(os.path.join(BASE_DIR, 'models/pt.pkl'), 'rb'))
    books = pickle.load(open(os.path.join(BASE_DIR, 'models/books.pkl'), 'rb'))
    similarity_scores = pickle.load(open(os.path.join(BASE_DIR, 'models/similarity_scores.pkl'), 'rb'))
except FileNotFoundError as e:
    print(f"ERROR: A data file was not found. Make sure the 'models' folder is in the correct place.")
    print(e)
    exit()

# --- Initialize Flask App ---
app = Flask(__name__)

# --- Route for the Home Page (Top 50 Books) ---
@app.route('/')
def index():
    return render_template('index.html',
                           book_name=list(popular_df['Book-Title'].values),
                           author=list(popular_df['Book-Author'].values),
                           image=list(popular_df['Image-URL-M'].values),
                           votes=list(popular_df['num_ratings'].values),
                           rating=[round(r, 2) for r in popular_df['avg_rating'].values] # Round ratings for display
                           )

# --- Route for the Recommendation Page ---
@app.route('/recommend')
def recommend_ui():
    # Pass the list of all book titles for the dropdown
    book_titles = list(pt.index)
    return render_template('recommend.html', book_titles=book_titles)


# --- Route to Handle the Recommendation Logic ---
@app.route('/recommend_books', methods=['POST'])
def recommend():
    user_input = request.form.get('user_input')
    book_titles = list(pt.index) # We need this list for rendering the page again

    # If nothing is selected, just return to the page
    if not user_input:
        return render_template('recommend.html', book_titles=book_titles)

    try:
        # Find the index of the user's selected book
        index = np.where(pt.index == user_input)[0][0]
        # Get the top 5 most similar books
        similar_items = sorted(list(enumerate(similarity_scores[index])), key=lambda x: x[1], reverse=True)[1:6]

        data = []
        for i in similar_items:
            item = []
            temp_df = books[books['Book-Title'] == pt.index[i[0]]]
            if not temp_df.empty:
                item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Title'].values))
                item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Author'].values))
                item.extend(list(temp_df.drop_duplicates('Book-Title')['Image-URL-M'].values))
                data.append(item)
        
        # Render the page again, this time with the recommendation data
        return render_template('recommend.html', data=data, book_titles=book_titles, selected_book=user_input)

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        # In case of an error, just return to the recommendation page
        return render_template('recommend.html', book_titles=book_titles)


# --- Run the App ---
if __name__ == '__main__':
    app.run(debug=True)
