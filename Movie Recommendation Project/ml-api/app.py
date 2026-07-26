from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
CORS(app)

# Load Data
movies_dict = pickle.load(open('movies_dict.pkl', 'rb'))
movies_df = pd.DataFrame(movies_dict)
movie_embeddings = pickle.load(open('movie_embeddings.pkl', 'rb'))
nlp_model = SentenceTransformer('all-MiniLM-L6-v2')

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json
    try:
        if 'prompt1' in data and 'prompt2' in data:
            vec1 = nlp_model.encode([data['prompt1']])
            vec2 = nlp_model.encode([data['prompt2']])
            target_vector = (vec1 + vec2) / 2.0
        else:
            target_vector = nlp_model.encode([data.get('prompt', '')])

        similarity_scores = cosine_similarity(target_vector, movie_embeddings)[0]
        movie_list = sorted(list(enumerate(similarity_scores)), reverse=True, key=lambda x: x[1])[0:5]
        
        results = []
        for i in movie_list:
            row = movies_df.iloc[i[0]]
            results.append({
                "title": str(row['title']),
                "plot": str(row['plot']) # Synopsis ke liye plot bhej rahe hain
            })
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)