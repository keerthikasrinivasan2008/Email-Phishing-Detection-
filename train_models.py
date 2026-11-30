import time
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix)

from preprocess import load_clean_data

df = load_clean_data()
X_text = df["clean_text"]
y = df["label"]

# 80% of emails for training, 20% held back for testing
X_train_text, X_test_text, y_train, y_test = train_test_split(
    X_text, y, test_size=0.2, random_state=42, stratify=y
)

# Convert text to numbers. Learn the word weights from training emails only.
vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
X_train = vectorizer.fit_transform(X_train_text)
X_test = vectorizer.transform(X_test_text)

models = {
    "Naive Bayes": MultinomialNB(),
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
}

results = []
for name, model in models.items():
    print(f"Training {name}...")
    start = time.time()
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    seconds = time.time() - start

    results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions),
        "Recall": recall_score(y_test, predictions),
        "F1": f1_score(y_test, predictions),
        "Seconds": round(seconds, 1),
    })

    cm = confusion_matrix(y_test, predictions)
    print(f"Confusion matrix for {name}:")
    print(f"  Safe emails correctly called safe:       {cm[0][0]}")
    print(f"  Safe emails wrongly called phishing:     {cm[0][1]}")
    print(f"  Phishing emails wrongly called safe:     {cm[1][0]}")
    print(f"  Phishing emails correctly caught:        {cm[1][1]}\n")

results_df = pd.DataFrame(results).round(4)
print("Comparison (higher is better, except Seconds):")
print(results_df.to_string(index=False))

best = results_df.sort_values("F1", ascending=False).iloc[0]
print("\nBest model by F1-score:", best["Model"]) 