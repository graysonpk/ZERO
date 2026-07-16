
import requests
import discord  # type: ignore
import asyncio
import time
from dotenv import load_dotenv
import os
load_dotenv() 
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
MY_USER_ID = os.getenv("DISCORD_MY_USER_ID")

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print(f"Bot online as {bot.user}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.content:
        # run ask_jarvis in a thread so it doesn't block the bot
        loop = asyncio.get_event_loop()
        output = await loop.run_in_executor(None, ask_jarvis, message.content)
        
        await message.reply(output["response"])

    # print any filenames attached
    if message.attachments:
        for attachment in message.attachments:
            # download the file
            file_data = await attachment.read()
            
            # save it locally
            file_path = f"downloads/{attachment.filename}"
            os.makedirs("downloads", exist_ok=True)
            
            with open(file_path, "wb") as f:
                f.write(file_data)
            
            print(f"Downloaded: {attachment.filename}")
            
            # open it on your computer
            os.startfile(file_path)  # Windows only
            
            await message.reply(f"Opening {attachment.filename} for you sir.")
            

def sendmessgae(text):
    headers = {"Authorization": f"Bot {BOT_TOKEN}"}
    
    dm = requests.post(
        "https://discord.com/api/v10/users/@me/channels",
        headers=headers,
        json={"recipient_id": MY_USER_ID}
    ).json()
    
    print(dm)  # ← shows if step 1 failed
    
    result = requests.post(
        f"https://discord.com/api/v10/channels/{dm['id']}/messages",
        headers=headers,
        json={"content": text}
    ).json()
    
    print(result)  # ← shows if step 2 failed

# discord("Jarvis: you've been coding for 3 hours, take a break.")


import threading
from main import *
def run_discord_bot_ai():
    bot.run(BOT_TOKEN)


discord_thread = threading.Thread(target=run_discord_bot_ai)
discord_thread.daemon = True
discord_thread.start()


while True:
    time.sleep(1)