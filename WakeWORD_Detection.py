import pyaudio
import numpy as np
import librosa
import pickle
def main():
    print('Launching zero')
# load the saved model
def listen():
    with open("wake_word_model.pkl", "rb") as f:
        model = pickle.load(f)

    def extract_features_from_audio(audio, sample_rate=16000):
        mfcc = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
        mfcc_fixed = librosa.util.fix_length(mfcc, size=40, axis=1)
        return mfcc_fixed.flatten()

    SAMPLE_RATE = 16000
    CHUNK = 1024
    WINDOW_SECONDS = 2
    WINDOW_SAMPLES = SAMPLE_RATE * WINDOW_SECONDS
    THRESHOLD = 0.85  # confidence needed to trigger

    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=SAMPLE_RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    print("Listening for 'Zero'... press Ctrl+C to stop")

    buffer = np.zeros(WINDOW_SAMPLES)

    THRESHOLD = 0.95  # raise confidence requirement
    VOLUME_THRESHOLD = 0.02  # only check if loud enough

    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)
        chunk_audio = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        
        # slide the buffer
        buffer = np.roll(buffer, -len(chunk_audio))
        buffer[-len(chunk_audio):] = chunk_audio
        
        # only run model if there is actual sound
        volume = np.abs(chunk_audio).mean()
        if volume < VOLUME_THRESHOLD:
            continue
        
        features = extract_features_from_audio(buffer)
        features = features.reshape(1, -1)
        
        confidence = model.predict_proba(features)[0][1]
        
        print(f"Volume: {volume:.4f} Confidence: {confidence:.2f}")
        
        if confidence > THRESHOLD:
            print(f"ZERO detected! ({confidence * 100:.1f}% confident)")
            main()
            break