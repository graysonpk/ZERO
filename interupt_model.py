# import pandas as pd

# df = pd.read_csv(r"C:\Users\grays\Desktop\ZERO\ZERO\rl_training_data.csv")
# X = df.drop("correct_action", axis=1).values
# y = df["correct_action"].values

# from sklearn.neural_network import MLPClassifier
# from sklearn.model_selection import train_test_split
# import pickle

# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# model = MLPClassifier(
#     hidden_layer_sizes=(64, 32),
#     max_iter=1000,
#     random_state=42
# )

# model.fit(X_train, y_train)

# accuracy = model.score(X_test, y_test)
# print(f"Accuracy: {accuracy * 100:.1f}%")
# with open("interrupt_model.pkl", "wb") as f:
#     pickle.dump(model, f)
# print("Saved!")


#how to use: 

import pickle
import numpy as np

# load
with open(r"C:\Users\grays\Desktop\ZERO\ZERO\interrupt_model.pkl", "rb") as f:
    model = pickle.load(f)

def should_interrupt(context):
    features = np.array([[
        context["hour"],
        context["day_of_week"],
        context["person_in_room"],
        context["music_playing"],
        context["has_event_in_30_mins"],
        context["has_event_in_15_mins"],
        context["currently_in_event"],
        context["minutes_until_next_grayson_event"],
    ]])
    
    prediction = model.predict(features)[0]
    confidence = model.predict_proba(features)[0][prediction]
    
    print(f"Decision: {'interrupt' if prediction == 1 else 'wait'} ({confidence * 100:.1f}%)")
    return bool(prediction)

# test it
from interruption import get_full_context
context = get_full_context()
should_interrupt(context)