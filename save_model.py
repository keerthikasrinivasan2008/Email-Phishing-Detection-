import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

from preprocess import load_clean_data, clean_text

MODEL_FOLDER = "model"
MODEL_PATH = os.path.join(MODEL_FOLDER, "phishing_model.joblib")
VECTORIZER_PATH = os.path.join(MODEL_FOLDER, "vectorizer.joblib")

# Prepare the data exactly as in train_models.py
df = load_clean_data()
X_text = df["clean_text"]
y = df["label"]

X_train_text, X_test_text, y_train, y_test = train_test_split(
    X_text, y, test_size=0.2, random_state=42, stratify=y
)

vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
X_train = vectorizer.fit_transform(X_train_text)
X_test = vectorizer.transform(X_test_text)

# Train the best model
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

test_f1 = f1_score(y_test, model.predict(X_test))
print("Test F1-score:", round(test_f1, 4))

# Save both files into the model folder
os.makedirs(MODEL_FOLDER, exist_ok=True)
joblib.dump(model, MODEL_PATH)
joblib.dump(vectorizer, VECTORIZER_PATH)
print("Saved model to:", MODEL_PATH)
print("Saved vectorizer to:", VECTORIZER_PATH)

# Quick check with two sample emails
samples = [
    "Dear customer, your account is suspended. Click here to verify your password now: http://secure-login.example.com",
    "Hi team, the meeting notes from Tuesday are attached. Let me know if you have questions.",
]
sample_X = vectorizer.transform([clean_text(s) for s in samples])
for text, pred in zip(samples, model.predict(sample_X)):
    label = "PHISHING" if pred == 1 else "SAFE"
    print(label, "-", text[:60] + "...")