import os
from pydub import AudioSegment

folders = [
    r"C:\Users\grays\Desktop\ZERO\ZERO\Postive_audioData",
    r"C:\Users\grays\Desktop\ZERO\ZERO\Negitive_audioData"
]

for folder in folders:
    for filename in os.listdir(folder):
        if filename.endswith(".m4a"):
            m4a_path = os.path.join(folder, filename)
            wav_path = os.path.join(folder, filename.replace(".m4a", ".wav"))
            audio = AudioSegment.from_file(m4a_path, format="m4a")
            audio = audio.set_frame_rate(16000).set_channels(1)
            audio.export(wav_path, format="wav")
            print(f"Converted {filename}")

print("Done!")