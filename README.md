# PhishGuard: Email Phishing Detection Using Machine Learning

PhishGuard is a web application that analyzes suspicious emails and estimates whether they are phishing or safe. It shows a risk score, a colored word heatmap that explains the result, and checks for suspicious links and wording.

## Features

- Secure registration and login, with passwords stored as hashes
- Email scanner with a PHISHING or SAFE verdict, risk score, and risk level
- Machine learning model (Logistic Regression) trained on 18,650 labeled emails
- Word heatmap showing which words pushed the score up or down
- Link checks for plain http, look-alike domains, URL shorteners, and raw IP addresses
- Wording checks for urgent language, requests for sensitive information, and generic greetings
- Private scan history, dashboard, and downloadable PDF reports
- AI Insights page and an interactive "Beat the AI" quiz

## Machine learning

- Dataset: Phishing Email Detection collection by Cyber Cop (Kaggle), 18,650 emails
- Split: 80% for training, 20% held back for testing
- Algorithms compared: Naive Bayes, Logistic Regression, Random Forest
- Best model: Logistic Regression, F1-score of about 0.95 on the test emails
- Text features: TF-IDF with unigrams and bigrams

## Tech stack

Python, Flask, SQLite, scikit-learn, Pandas, NumPy, HTML, CSS, JavaScript, Chart.js, ReportLab

## Run it on your computer

1. Install Python 3.12 or newer.
2. Download or clone this repository.
3. Create a virtual environment and install the libraries:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install flask pandas numpy scikit-learn joblib reportlab
   ```

4. Start the app:

   ```
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

The dataset is not included. The trained model files are in the `model` folder, so the app runs without retraining.

## Limitations

The model learned from one dataset, so newer scam styles may get past it. Predictions are estimates, not proof of phishing. The app never opens links or attachments from submitted emails.

## Project structure

- `app.py`: Flask routes and the prediction API
- `model/`: the trained model and text converter
- `templates/`: HTML pages
- `static/`: CSS and JavaScript
- `train_models.py`, `save_model.py`: model training and saving
- `preprocess.py`, `analysis.py`, `heatmap.py`, `insights.py`, `beat_ai.py`, `report.py`, `dashboard_stats.py`, `database.py`: supporting modules
