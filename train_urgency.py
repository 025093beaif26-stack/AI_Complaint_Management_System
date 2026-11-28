import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

# Load dataset
data = pd.read_csv("urgency.csv")

# Create AI model
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('classifier', LogisticRegression(max_iter=1000))
])

# Train model
model.fit(data['complaint'], data['urgency'])

# Save model
joblib.dump(model, 'urgency_model.pkl')

print("Urgency Model Trained Successfully!")