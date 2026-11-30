import re

WORD_TOKEN = re.compile(r"\w+|\s+|[^\w\s]+")


def build_heatmap(text, vectorizer, model, features):
    """Splits the original email into pieces and measures each word's effect.

    A word's effect = its TF-IDF value in this email x its learned weight.
    Positive effects push toward phishing. Negative effects push toward safe.
    """
    vocabulary = vectorizer.vocabulary_
    weights = model.coef_[0]
    values = features.toarray()[0]

    pieces = []
    for token in WORD_TOKEN.findall(text):
        value = 0.0
        if token[0].isalnum() or token[0] == "_":
            # Match the same cleaning the model used: lowercase letters only
            key = re.sub(r"[^a-z]", "", token.lower())
            index = vocabulary.get(key)
            if index is not None:
                value = float(values[index] * weights[index])
        pieces.append({"text": token, "value": value})

    # Scale every effect against the strongest word in this email
    biggest = max((abs(piece["value"]) for piece in pieces), default=0.0)
    for piece in pieces:
        piece["value"] = round(piece["value"], 4)
        if biggest > 0:
            piece["intensity"] = round(abs(piece["value"]) / biggest, 3)
        else:
            piece["intensity"] = 0.0

    return pieces