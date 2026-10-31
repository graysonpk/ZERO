import pywhatkit as py

# open google and search
def web_search(query):
    py.search(query)


# get weather
import asyncio
import json
import aiohttp
from dotenv import load_dotenv
import os
load_dotenv() 

async def get_weather_forecast(latitude, longitude):
    point_url = f"https://api.weather.gov/points/{latitude},{longitude}"
    
    async with aiohttp.ClientSession() as session:
        # Get the forecast URL from the points endpoint
        async with session.get(point_url) as response:
            if response.status != 200:
                print(f"Error getting point data: HTTP {response.status}")
                return None
            data = await response.json()
            forecast_url = data['properties']['forecast']
        
        # Get the actual forecast data
        async with session.get(forecast_url) as forecast_response:
            if forecast_response.status != 200:
                print(f"Error getting forecast data: HTTP {forecast_response.status}")
                return None
            forecast_data = await forecast_response.json()
            return forecast_data['properties']['periods']

async def main_weather():
    latitude, longitude = 37.8771, -122.1797  # Orinda, California
    
    try:
        periods = await get_weather_forecast(latitude, longitude)
        
        if periods is None:
            print("Failed to get weather data")
            return

        # Show only today's periods (usually first 2: day and night, or just current)
        today_periods = periods[:1]

        for period in today_periods:
            if 'detailedForecast' in period and period['detailedForecast']:
                return period['detailedForecast']
            
            
    except Exception as e:
        print(f"An error occurred: {e}")

def get_weather():
    result = asyncio.run(main_weather())
    print(result)
    return result

#--------------------------

# open app

import subprocess

def open_app(app_name):
    subprocess.Popen(["open", "-a", app_name])


# play musics ------


import spotipy
from spotipy.oauth2 import SpotifyOAuth

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id= os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_API_KEY"),
    redirect_uri="http://127.0.0.1:8888/callback",
    scope="user-modify-playback-state user-read-playback-state"
))

def play_music(song=None, artist=None):
    query = ""
    if song and artist:
        query = f"track:{song} artist:{artist}"
    elif song:
        query = song
    elif artist:
        query = f"artist:{artist}"

    results = sp.search(q=query, type="track", limit=1)
    tracks = results["tracks"]["items"]

    if not tracks:
        return "No track found"

    track_uri = tracks[0]["uri"]
    track_name = tracks[0]["name"]
    artist_name = tracks[0]["artists"][0]["name"]

    sp.start_playback(uris=[track_uri])
    return f"Playing {track_name} by {artist_name}"

def pause_music():
    sp.pause_playback()
    return "Paused"

def resume_music():
    sp.start_playback()
    return "Resumed"

def next_track():
    sp.next_track()
    return "Skipped to next track"

def previous_track():
    sp.previous_track()
    return "Went back to previous track"

def set_volume(volume):
    sp.volume(int(volume))
    return f"Volume set to {volume}%"

def get_current_track():
    current = sp.current_playback()
    if current and current["is_playing"]:
        track = current["item"]["name"]
        artist = current["item"]["artists"][0]["name"]
        return f"Currently playing {track} by {artist}"
    return "Nothing is playing"


#-----------Set-TIMER------------------------/*
import os
import time
import threading

def notification(title, subtitle, text):
    apple_script = f'display notification "{text}" with title "{title}" subtitle "{subtitle}"'
    os.system(f"osascript -e '{apple_script}'")

def timer(hours, minutes, seconds, label):
    total_seconds = (hours * 3600) + (minutes * 60) + seconds
    time.sleep(total_seconds)
    notification("TIMER UP", label, "YOUR TIMER IS UP")

def set_timer(hours=0, minutes=0, seconds=0, label="Timer"):
    t = threading.Thread(target=timer, args=(hours, minutes, seconds, label))
    t.daemon = True
    t.start()
    return f"Timer set for {hours}h {minutes}m {seconds}s"


#-----------Get wether-------------#

import asyncio
import json
import aiohttp

async def get_weather_forecast(latitude, longitude):
    point_url = f"https://api.weather.gov/points/{latitude},{longitude}"
    
    async with aiohttp.ClientSession() as session:
        # Get the forecast URL from the points endpoint
        async with session.get(point_url) as response:
            if response.status != 200:
                print(f"Error getting point data: HTTP {response.status}")
                return None
            data = await response.json()
            forecast_url = data['properties']['forecast']
        
        # Get the actual forecast data
        async with session.get(forecast_url) as forecast_response:
            if forecast_response.status != 200:
                print(f"Error getting forecast data: HTTP {forecast_response.status}")
                return None
            forecast_data = await forecast_response.json()
            return forecast_data['properties']['periods']

async def feathcing_weather():
    latitude, longitude = 37.8771, -122.1797  # Orinda, California
    
    try:
        periods = await get_weather_forecast(latitude, longitude)
        
        if periods is None:
            print("Failed to get weather data")
            return

        # Show only today's periods (usually first 2: day and night, or just current)
        today_periods = periods[:1]

        for period in today_periods:
            if 'detailedForecast' in period and period['detailedForecast']:
                return period['detailedForecast']
            
            
    except Exception as e:
        print(f"An error occurred: {e}")



def get_weather():
    result = asyncio.run(feathcing_weather())
    return result

#------------------Save_notes--------------------#
import json
def save_note(title,content):
    note = title,content
    with open("jarvis_notes.json", "w") as f:
        json.dump(note, f, indent=4)

    return note

def read_notes():
    with open("jarvis_notes.json", "r") as file:
        notes = json.load(file)
    return notes


#-----------take screenshot------------#

import pyautogui
import base64
import json
import requests
def take_screenShot():
    screenshot = pyautogui.screenshot()
    screenshot.save("my_screenshot.png")
    print("screen shoted")
def anilize_screenshot(image_path, prompt):
    
    # Read and encode image
    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode('utf-8')
    
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model": "llava",
        "prompt": prompt,
        "images": [image_data],
        "stream": False
    }
    
    response = requests.post(url, json=payload)
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(f"Invalid JSON returned from {url}: {response.text}")

    if response.status_code != 200:
        raise RuntimeError(f"API error {response.status_code}: {data}")

    if isinstance(data, dict):
        if "response" in data:
            return data["response"]
        if "output" in data:
            return data["output"]
        if "result" in data:
            return data["result"]
        if "results" in data:
            return data["results"]
        raise KeyError(f"Unexpected API response structure: {data}")

    return data
#------------run-code-----------------------#
def run_code(filename):
    subprocess.run(["python", filename])

# browser control: 

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

driver = None

def start_browser():
    global driver
    driver = uc.Chrome(version_main=148)
    return "Browser opened"

def open_url(url):
    global driver
    if not driver:
        start_browser()
    if not url.startswith("http"):
        url = "https://" + url
    driver.get(url)
    return f"Opened {url}"

def google_search(query):
    global driver
    if not driver:
        start_browser()
    driver.get("https://www.google.com")
    time.sleep(2)
    search_box = driver.find_element(By.NAME, "q")
    search_box.send_keys(query)
    search_box.send_keys(Keys.RETURN)
    time.sleep(3)
    return f"Searched for {query}"

def get_page_text():
    global driver
    if not driver:
        return "No browser open"
    return driver.find_element(By.TAG_NAME, "body").text[:2000]

def click_element(text):
    global driver
    try:
        # try exact link text
        element = driver.find_element(By.PARTIAL_LINK_TEXT, text)
        element.click()
        return f"Clicked {text}"
    except:
        try:
            # try button
            element = driver.find_element(By.XPATH, f"//button[contains(text(), '{text}')]")
            element.click()
            return f"Clicked button {text}"
        except:
            try:
                # try any element
                element = driver.find_element(By.XPATH, f"//*[contains(text(), '{text}')]")
                element.click()
                return f"Clicked element {text}"
            except Exception as e:
                return f"Could not find: {text} — {e}"

def fill_input(placeholder, value):
    global driver
    try:
        field = driver.find_element(By.XPATH, f"//input[@placeholder='{placeholder}']")
        field.clear()
        field.send_keys(value)
        return f"Filled {placeholder} with {value}"
    except:
        return f"Could not find input: {placeholder}"

def scroll_page(direction="down"):
    global driver
    if direction == "down":
        driver.execute_script("window.scrollBy(0, 500)")
    else:
        driver.execute_script("window.scrollBy(0, -500)")
    return f"Scrolled {direction}"

def close_browser():
    global driver
    if driver:
        driver.quit()
        driver = None
    return "Browser closed"

def take_browser_screenshot(filename="browser_screenshot.png"):
    global driver
    driver.save_screenshot(filename)
    return f"Screenshot saved as {filename}"



def amazon_search(query):
    global driver
    if not driver:
        start_browser()
    driver.get("https://www.amazon.com")
    time.sleep(2)
    try:
        search_box = driver.find_element(By.ID, "twotabsearchtextbox")
        search_box.clear()
        search_box.send_keys(query)
        search_box.send_keys(Keys.RETURN)
        time.sleep(3)
        return f"Searched Amazon for {query}"
    except Exception as e:
        return f"Could not search Amazon: {e}"


def createThread(function, *arg):
    thread = threading.Thread(target = function, args = arg)
    thread.daemon = True
    thread.start()
def createNewTools(prompt, newTool = False):
    pass