import re
import pandas as pd

DATA_PATH = "data/Phishing_Email.csv"
TEXT_COLUMN = "Email Text"
LABEL_COLUMN = "Email Type"


def clean_text(text):
    """Turn one raw email into simple lowercase words."""
    text = str(text).lower()
    # Replace web addresses with the word "url"
    text = re.sub(r"http\S+|www\.\S+", " url ", text)
    # Remove HTML tags such as <div> or <br>
    text = re.sub(r"<[^>]+>", " ", text)
    # Replace email addresses with the word "emailaddress"
    text = re.sub(r"\S+@\S+", " emailaddress ", text)
    # Keep only letters and spaces
    text = re.sub(r"[^a-z\s]", " ", text)
    # Collapse extra spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_clean_data():
    df = pd.read_csv(DATA_PATH, encoding="latin-1")
    # Remove rows with a missing email text or label
    df = df.dropna(subset=[TEXT_COLUMN, LABEL_COLUMN])
    # Phishing = 1, Safe = 0
    df["label"] = df[LABEL_COLUMN].str.strip().map(
        {"Phishing Email": 1, "Safe Email": 0}
    )
    df = df.dropna(subset=["label"])
    df["label"] = df["label"].astype(int)
    df["clean_text"] = df[TEXT_COLUMN].apply(clean_text)
    # Remove emails that became empty after cleaning
    df = df[df["clean_text"] != ""]
    return df[["clean_text", "label"]]


if __name__ == "__main__":
    df = load_clean_data()
    print("Emails after cleaning:", len(df))
    print("\nLabel counts (1 = phishing, 0 = safe):")
    print(df["label"].value_counts())
    print("\nExample cleaned email:")
    print(df["clean_text"].iloc[0][:300])