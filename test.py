import edge_tts
import asyncio
import subprocess
import os

async def speak_async(text, voice="en-GB-RyanNeural"):
    communicate = edge_tts.Communicate(text, voice=voice)
    await communicate.save("speech.mp3")
    subprocess.Popen(["start", "speech.mp3"], shell=True)

def speak(text):
    asyncio.run(speak_async(text))

speak("ZERO is online sir.")