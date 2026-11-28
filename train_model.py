import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

# Load dataset
data = pd.read_csv("static/complaints.csv")

# Prepare AI model
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('classifier', LogisticRegression(max_iter=1000))
])

# Train model
model.fit(data['complaint'], data['category'])

# Save trained model
joblib.dump(model, 'complaint_model.pkl')

print("AI Model Trained Successfully!")