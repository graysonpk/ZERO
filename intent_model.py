import pandas as pd
import numpy as np

INTENTS = [
    "music",
    "timer",
    "app",
    "weather",
    "browser",
    "time",
    "notes",
    "screenshot",
    "chat",
    "coding",
    "create_tool",
]


def convert_sentance(sentence, vocab, word_to_index):
    vector = [0] * len(vocab)  # start with all zeros
    
    words = sentence.lower().split()
    for word in words:
        if word in word_to_index:
            index = word_to_index[word]
            vector[index] = 1
    
    return vector




def train_intent_model():
    df = pd.read_csv("intent_data.csv", dtype=str).fillna("")
    df["text"] = df["text"].str.strip()
    df["intent"] = df["intent"].str.strip()
    invalid_rows = df[~df["intent"].isin(INTENTS)]
    if not invalid_rows.empty:
        print(f"Skipping {len(invalid_rows)} rows with unknown intents.")
    df = df[df["intent"].isin(INTENTS)]
    if df.empty:
        raise ValueError("No training rows found for the supported intents.")

    vocab = set()

    for sentence in df["text"]:
        words = sentence.lower().split()
        for word in words:
            vocab.add(word)

    vocab = sorted(vocab)
    word_to_index = {}
    for i, word in enumerate(vocab):
        word_to_index[word] = i



    X = []
    for sentence in df["text"]:
        vector = convert_sentance(sentence, vocab, word_to_index)
        X.append(vector)


    X = []
    y = []

    for _, row in df.iterrows():
        vector = convert_sentance(row["text"], vocab, word_to_index)
        X.append(vector)
        y.append(INTENTS.index(row["intent"]))

    from sklearn.neural_network import MLPClassifier
    from sklearn.model_selection import train_test_split
    import pickle

    X, X_test, y, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # create the model
    model = MLPClassifier(
        hidden_layer_sizes=(512, 256, 128, 64),
        max_iter=5000,
        random_state=42,
        learning_rate_init=0.001,
        alpha=0.0001,
        activation='relu',
        solver='adam',
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=50  # increased from 20
    )



    # train it
    model.fit(X, y)

    accuracy = model.score(X_test, y_test)
    print(f"Accuracy: {accuracy * 100:.1f}%")

    import pickle

    with open("intent_model.pkl", "wb") as f:
        pickle.dump({
            "model": model,
            "vocab": vocab,
            "word_to_index": word_to_index,
            "intents": INTENTS
        }, f)

    print("Model saved!")






import csv
import os

def add_to_training_data(text, intent):
    file_exists = os.path.exists("intent_data.csv")
    with open("intent_data.csv", "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["text", "intent"])
        writer.writerow([text, intent])
    print(f"Added to training data: '{text}' → {intent}")

def edit_last_training_entry(new_intent):
    import pandas as pd
    df = pd.read_csv("intent_data.csv")
    if df.empty:
        return
    df.iloc[-1, df.columns.get_loc("intent")] = new_intent
    df.to_csv("intent_data.csv", index=False)
    print(f"Last entry updated to: {new_intent}")
