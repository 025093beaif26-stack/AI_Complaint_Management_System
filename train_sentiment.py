import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

# Load sentiment dataset
data = pd.read_csv("sentiment.csv")

# Create AI model
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('classifier', LogisticRegression(max_iter=1000))
])

# Train model
model.fit(data['text'], data['sentiment'])

# Save trained model
joblib.dump(model, 'sentiment_model.pkl')

print("Sentiment Model Trained Successfully!")