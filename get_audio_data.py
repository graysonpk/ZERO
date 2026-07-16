import librosa
import numpy as np

audio, sample_rate = librosa.load(r"C:\Users\grays\Desktop\ZERO\ZERO\Postive_audioData\Zero_001.wav", sr=16000)

print(f"Sample rate: {sample_rate}")
print(f"Audio length: {len(audio)} samples")
print(f"Duration: {len(audio) / sample_rate:.2f} seconds")
print(f"First 10 values: {audio[:10]}")

import librosa
import numpy as np

audio, sample_rate = librosa.load(r"C:\Users\grays\Desktop\ZERO\ZERO\Postive_audioData\Zero_001.wav", sr=16000)

mfcc = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)



mfcc_fixed = librosa.util.fix_length(mfcc, size=40, axis=1)
mfcc_flat = mfcc_fixed.flatten()




def extract_features(file_path):
    audio, sample_rate = librosa.load(file_path, sr=16000)
    mfcc = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
    mfcc_fixed = librosa.util.fix_length(mfcc, size=40, axis=1)
    mfcc_flat = mfcc_fixed.flatten()
    return mfcc_flat

# test it
features = extract_features(r"C:\Users\grays\Desktop\ZERO\ZERO\Postive_audioData\Zero_001.wav")


import os

def augment_audio(audio, sample_rate):
    augmented = []
    
    # add slight noise
    noise = audio + 0.005 * np.random.randn(len(audio))
    augmented.append(noise)
    
    # speed up slightly
    fast = librosa.effects.time_stretch(audio, rate=1.1)
    augmented.append(fast)
    
    # slow down slightly
    slow = librosa.effects.time_stretch(audio, rate=0.9)
    augmented.append(slow)
    
    # pitch shift up
    pitch_up = librosa.effects.pitch_shift(audio, sr=sample_rate, n_steps=1)
    augmented.append(pitch_up)
    
    # pitch shift down
    pitch_down = librosa.effects.pitch_shift(audio, sr=sample_rate, n_steps=-1)
    augmented.append(pitch_down)
    
    return augmented

# rebuild X and y with augmentation on positive examples only
X = []
y = []

positive_folder = r"C:\Users\grays\Desktop\ZERO\ZERO\Postive_audioData"
for filename in os.listdir(positive_folder):
    if filename.endswith(".wav"):
        path = os.path.join(positive_folder, filename)
        audio, sr = librosa.load(path, sr=16000)
        
        # original
        X.append(extract_features(path))
        y.append(1)
        
        # augmented versions
        for aug_audio in augment_audio(audio, sr):
            mfcc = librosa.feature.mfcc(y=aug_audio, sr=sr, n_mfcc=13)
            mfcc_fixed = librosa.util.fix_length(mfcc, size=40, axis=1)
            X.append(mfcc_fixed.flatten())
            y.append(1)

negative_folder = r"C:\Users\grays\Desktop\ZERO\ZERO\Negitive_audioData"
for filename in os.listdir(negative_folder):
    if filename.endswith(".wav"):
        path = os.path.join(negative_folder, filename)
        audio, sr = librosa.load(path, sr=16000)
        X.append(extract_features(path))
        y.append(0)
        for aug_audio in augment_audio(audio, sr):
            mfcc = librosa.feature.mfcc(y=aug_audio, sr=sr, n_mfcc=13)
            mfcc_fixed = librosa.util.fix_length(mfcc, size=40, axis=1)
            X.append(mfcc_fixed.flatten())
            y.append(0)

X = np.array(X)
y = np.array(y)

print(f"X shape: {X.shape}")
print(f"Positive examples: {sum(y == 1)}")
print(f"Negative examples: {sum(y == 0)}")


from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split

# split into training and testing
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# create and train the model
model = MLPClassifier(
    hidden_layer_sizes=(256, 128, 64, 32),
    max_iter=5000,
    random_state=42,
    learning_rate_init=0.001,
    alpha=0.0001,
    activation='relu',
    solver='adam',
    early_stopping=True,
    validation_fraction=0.1,
    n_iter_no_change=20
)
model.fit(X_train, y_train)

# test it
accuracy = model.score(X_test, y_test)
print(f"Accuracy: {accuracy * 100:.1f}%")

import pickle

with open("wake_word_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model saved!")