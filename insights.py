import numpy as np


def get_top_words(model, vectorizer, limit=15):
    """Lists the words with the strongest weights in each direction.

    The model learned one weight per word. Positive weights push an
    email toward phishing, and negative weights push it toward safe.
    """
    feature_names = vectorizer.get_feature_names_out()
    weights = model.coef_[0]
    order = np.argsort(weights)  # from most safe to most phishing

    phishing = []
    for index in order[::-1][:limit]:
        if weights[index] > 0:
            phishing.append({"word": str(feature_names[index]), "weight": float(weights[index])})

    safe = []
    for index in order[:limit]:
        if weights[index] < 0:
            safe.append({"word": str(feature_names[index]), "weight": float(-weights[index])})

    # Scale every bar against the single strongest word so the bars can be compared
    all_items = phishing + safe
    biggest = max([item["weight"] for item in all_items] or [1.0])
    for item in all_items:
        item["percent"] = round(item["weight"] / biggest * 100)
        item["weight"] = round(item["weight"], 3)

    return {"phishing_words": phishing, "safe_words": safe}