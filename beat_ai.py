"""The 'Beat the AI' game.

The sample emails below have known answers. The answers are only sent to the
browser after the player submits their guesses. The AI's answer is calculated
live by the trained model, so nothing is written in advance.

Game rounds are not saved to any user's scan history.
"""
import random

from preprocess import clean_text

SAMPLES = [
    {
        "id": 1,
        "label": 1,
        "text": (
            "Hi, we noticed a sign-in to your account from a new device. "
            "If this was not you, verify your account within 24 hours at "
            "http://account-verify-now.net/login to avoid suspension."
        ),
    },
    {
        "id": 2,
        "label": 0,
        "text": (
            "Hi team, the sprint review has moved to 3 pm on Thursday. "
            "The agenda is in the shared drive. See you there. Priya"
        ),
    },
    {
        "id": 3,
        "label": 1,
        "text": (
            "Hi Sam, the invoice for last month is attached. Please open the "
            "file and enable editing to view the payment details. Regards, Accounts"
        ),
    },
    {
        "id": 4,
        "label": 0,
        "text": (
            "Thanks for booking with us. Your flight to Chennai is confirmed "
            "for Friday at 9:40 am. Check-in opens 24 hours before departure "
            "on our website: https://www.skyways-air.com/checkin"
        ),
    },
    {
        "id": 5,
        "label": 1,
        "text": (
            "Your parcel could not be delivered because the address is incomplete. "
            "Confirm your details at https://parcel-redelivery-track.co/confirm "
            "and pay a small fee to reschedule delivery."
        ),
    },
    {
        "id": 6,
        "label": 0,
        "text": (
            "Your monthly statement is ready. You can view it by signing in to "
            "the official app on your phone. No action is needed. Thank you."
        ),
    },
]


def public_samples():
    """The emails the player sees. Answers are not included."""
    items = [{"id": s["id"], "text": s["text"]} for s in SAMPLES]
    random.shuffle(items)
    return items


def play_round(guesses, model, vectorizer):
    """Scores the player's guesses and the AI's predictions against the true labels."""
    player_score = 0
    ai_score = 0
    results = []

    for sample in SAMPLES:
        key = str(sample["id"])
        guess_text = guesses.get(key)
        guess_label = {"Phishing": 1, "Safe": 0}.get(guess_text)

        features = vectorizer.transform([clean_text(sample["text"])])
        ai_label = int(model.predict(features)[0])
        ai_percent = round(float(model.predict_proba(features)[0][1]) * 100, 1)

        player_right = guess_label == sample["label"]
        ai_right = ai_label == sample["label"]
        player_score += int(player_right)
        ai_score += int(ai_right)

        results.append({
            "id": sample["id"],
            "truth": "Phishing" if sample["label"] == 1 else "Safe",
            "your_guess": guess_text or "No answer",
            "your_right": player_right,
            "ai_prediction": "Phishing" if ai_label == 1 else "Safe",
            "ai_percent": ai_percent,
            "ai_right": ai_right,
        })

    return {
        "total": len(SAMPLES),
        "player_score": player_score,
        "ai_score": ai_score,
        "results": results,
    }