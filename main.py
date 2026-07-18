#imports
import pickle
import pyaudio
import wave
import whisper
import os
from pynput import keyboard
import ollama
import json
from dotenv import load_dotenv
from tools.Calender import get_calendar_service,get_events, add_event
import os
import threading
from intent_model import add_to_training_data
load_dotenv()  # reads the .env file
from tools.tools import (
    open_app,
    web_search,
    get_weather,
    play_music,
    pause_music,
    resume_music,
    next_track,
    previous_track,
    set_volume,
    get_current_track,
    set_timer,
    save_note,
    read_notes,
    take_screenShot,
    anilize_screenshot,
    run_code,
    start_browser,
    open_url,
    google_search,
    get_page_text,
    click_element,
    fill_input,
    scroll_page,
    close_browser,
    take_browser_screenshot,
    amazon_search
)
from memory_code import print_conversations
import time
import datetime
from intent_model import add_to_training_data, edit_last_training_entry

# global stuff
last_INTENT = []
last_message_time = time.time()
SLEEPING = False
def boot_system():
    try:
        with open("intent_model.pkl", "rb") as f:
            data = pickle.load(f)
            print('Intent model loaded')
    except:
        print(" ⚠️ couldn't load intent model")

    try:
        with open("wake_word_model.pkl", "rb") as f:
            data = pickle.load(f)
            print('Wake word model loaded')

    except:
        print(" ⚠️ couldn't load Wake word model")

    try:
        get_calendar_service()
        print('Calendar Service connected')

    except:
        print(" ⚠️ couldn't connect to calendar")

    # start threads
    
    # thread = threading.Thread(target=)
    # thread.daemon = True
    # thread.start()

    import threading
    from interruption import get_full_context,save_context
    import datetime
    import time
    
    def context_monitor():
        while True:
            try:
                context = get_full_context()
                save_context(context)
                print(f"Context saved at {datetime.now().strftime('%H:%M:%S')}")
            except Exception as e:
                print(f"Context monitor error: {e}")
            time.sleep(300)  # 5 minutes

    def start_context_monitor():
        t = threading.Thread(target=context_monitor)
        t.daemon = True
        t.start()
        print("Context monitor started — updating every 5 minutes")

def create_demon_thread(function):
    thread = threading.Thread(target=function)
    thread.daemon = True
    thread.start()

# test


def sleepMode():
    global SLEEPING
    if SLEEPING:
        return
    SLEEPING = True
    print('ZERO is now in sleep mode. Say something to wake me up.')


def should_sleep():
    return not SLEEPING and (time.time() - last_message_time) > 60


def wake_up():
    global SLEEPING
    if not SLEEPING:
        return
    SLEEPING = False
    print('ZERO is awake again.')


def checkforSleep():
    while True:
        time.sleep(10)
        if SLEEPING:
            continue
        elapsed = time.time() - last_message_time
        if elapsed > 60:
            sleepMode()


#create_demon_thread(checkforSleep)


def menu():
    print("""
╔══════════════════════════════════════╗
║              Z E R O                 ║
║         Personal AI Assistant        ║
╠══════════════════════════════════════╣
║                                      ║
║   ?     Help                         ║
║   0     Conversation List            ║
║   1     Tools                        ║
║   2     Update  (coming soon)        ║
║   3     Train Intent                 ║
║                                      ║
║                                      ║
║                                      ║
╚══════════════════════════════════════╝
""")
    choice = input("  → ").strip()
    return choice


def wrongINTENT(user):
    print(f"""
╔══════════════════════════════════════╗
║              Z E R O                 ║
║          INTENT ERROR                ║
╠══════════════════════════════════════╣
║                                      ║
║     last intent: {last_INTENT[-1] if last_INTENT else 'none'}       
║      0     change                    ║
║      1     exit                      ║
╚══════════════════════════════════════╝
""")
    choice1 = input("Enter: ")
    if choice1 == "0":
        new_intent = input("Enter correct intent: ").strip()
        if new_intent in INTENTS:  # use the already loaded INTENTS
            edit_last_training_entry(new_intent)
            last_INTENT[-1] = new_intent
            print(f"Corrected to: {new_intent}")
        else:
            print(f"Invalid. Options: {INTENTS}")
            wrongINTENT(user)
    elif choice1 == "1":
        last_INTENT.clear()


from memory_code import start_conversation,end_conversation,save_message,load_conversation
import ollama
import json

conversation_history = []
current_conversation_id = start_conversation()

SYSTEM_PROMPT = """You are ZERO, a personal AI assistant.

You have access to these tools:
- web_search(query)
- get_weather()
- open_app(app_name)
- play_music(song, artist)
- pause_music()
- resume_music()
- next_track()
- previous_track()
- set_volume(volume)
- get_current_track()
- set_timer(hours, minutes, seconds, label)
- save_note(title, content)
- read_notes()
- take_screenshot()
- amazon_search(query)
- google_search(query)
- open_url(url)

Always respond in this exact JSON format:
{
    "response": "your full response here",
    "short_response": "one sentence version",
    "actions": [{"tool": "tool_name", "params": {"param": "value"}}],
    "steps": [],
    "memory": ""
}

Rules:
- actions is always a list, use [] if no tools needed
- never break the JSON format"""

TOOLS = {
    "web_search": web_search,
    "get_weather": get_weather,
    "open_app": open_app,
    "play_music": play_music,
    "pause_music": pause_music,
    "resume_music": resume_music,
    "next_track": next_track,
    "previous_track": previous_track,
    "set_volume": set_volume,
    "get_current_track": get_current_track,
    "set_timer": set_timer,
    "save_note": save_note,
    "read_notes": read_notes,
    "take_screenshot": take_screenShot,
    "analyze_screenshot": anilize_screenshot,
    "run_code": run_code,
    "start_browser": start_browser,
    "open_url": open_url,
    "google_search": google_search,
    "get_page_text": get_page_text,
    "click_element": click_element,
    "fill_input": fill_input,
    "scroll_page": scroll_page,
    "close_browser": close_browser,
    "amazon_search": amazon_search,
}




def take_actions(output):
    actions = output.get("actions", [])
    
    if not actions:
        return {}
    
    results = {}
    
    for action in actions:
        tool = action.get("tool")
        params = action.get("params", {})
        
        if tool in TOOLS:
            print(f"  → Running {tool}...")
            try:
                result = TOOLS[tool](**params)
                results[tool] = result
                print(f"  ✓ {tool}: {result}")
            except Exception as e:
                results[tool] = f"Error: {e}"
                print(f"  ✗ {tool} failed: {e}")
        else:
            print(f"  ✗ Unknown tool: {tool}")
    
    return results

def fast_path(intent, user_input):
    text = user_input.lower()
    
    if intent == "time":
        now = datetime.datetime.now().strftime("%I:%M %p on %A %B %d")
        return {"response": f"It is {now} sir.", "short_response": now, "actions": [], "steps": [], "memory": ""}
    
    if intent == "screenshot":
        return {"response": "Taking a screenshot sir.", "short_response": "Screenshot taken.", "actions": [{"tool": "take_screenshot", "params": {}}], "steps": [], "memory": ""}
    
    if intent == "weather":
        return {"response": "Checking the weather sir.", "short_response": "Checking weather.", "actions": [{"tool": "get_weather", "params": {}}], "steps": [], "memory": ""}
    
    if intent == "music":
        if any(w in text for w in ["pause", "stop"]):
            return {"response": "Pausing music sir.", "short_response": "Paused.", "actions": [{"tool": "pause_music", "params": {}}], "steps": [], "memory": ""}
        if any(w in text for w in ["next", "skip"]):
            return {"response": "Skipping track sir.", "short_response": "Skipping.", "actions": [{"tool": "next_track", "params": {}}], "steps": [], "memory": ""}
        if any(w in text for w in ["previous", "back"]):
            return {"response": "Going back sir.", "short_response": "Previous track.", "actions": [{"tool": "previous_track", "params": {}}], "steps": [], "memory": ""}
        if any(w in text for w in ["resume", "continue"]):
            return {"response": "Resuming music sir.", "short_response": "Resuming.", "actions": [{"tool": "resume_music", "params": {}}], "steps": [], "memory": ""}
        if any(w in text for w in ["volume up", "turn up"]):
            return {"response": "Turning up the volume sir.", "short_response": "Volume up.", "actions": [{"tool": "set_volume", "params": {"volume": 80}}], "steps": [], "memory": ""}
        if any(w in text for w in ["volume down", "turn down"]):
            return {"response": "Turning down the volume sir.", "short_response": "Volume down.", "actions": [{"tool": "set_volume", "params": {"volume": 30}}], "steps": [], "memory": ""}
        if any(w in text for w in ["what song", "what is playing", "current track"]):
            return {"response": "Checking what is playing sir.", "short_response": "Checking track.", "actions": [{"tool": "get_current_track", "params": {}}], "steps": [], "memory": ""}

    if intent == "notes":
        if any(w in text for w in ["read", "show", "what"]):
            return {"response": "Reading your notes sir.", "short_response": "Reading notes.", "actions": [{"tool": "read_notes", "params": {}}], "steps": [], "memory": ""}

    # not a fast path command
    return None

import numpy as np
from intent_model import *

import pickle
import numpy as np

with open("intent_model.pkl", "rb") as f:
    data = pickle.load(f)

intent_model = data["model"]
intent_vocab = data["vocab"]
intent_word_to_index = data["word_to_index"]
INTENTS = data["intents"]

def get_intent(text):
    global last_INTENT
    vector = np.array([convert_sentance(text, intent_vocab, intent_word_to_index)])
    prediction = intent_model.predict(vector)
    confidence = intent_model.predict_proba(vector)
    intent = INTENTS[prediction[0]]
    score = confidence[0][prediction[0]] * 100
    add_to_training_data(text, intent)
    return intent, score

import sqlite3
def reset_all_conversations():
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM conversations")
    conn.commit()
    conn.close()
    conversation_history.clear()
    print("All conversations cleared")

#reset_all_conversations()``


def chat(user_input, ID=None):
    
    global current_conversation_id
    global last_message_time, SLEEPING
    last_message_time = time.time()
    if SLEEPING:
        wake_up()
    
    if user_input.strip() == "/?":
        choice = menu()
        handle_menu(choice)
        return None
    
    if user_input.strip() == "/x":
        print(f"-------Last INTENT is wrong------")
        print(f"Last Intent: {last_INTENT}")
        wrongINTENT(user_input)
        print("----------------------------------")
        return None
    
    if ID:
        current_conversation_id = ID
        messages = load_conversation(ID)
        conversation_history.clear()
        conversation_history.extend(messages[-20:])
    
    if user_input.lower() in ["new conversation", "start over", "reset"]:
        end_conversation(current_conversation_id, "User ended conversation", "general")
        conversation_history.clear()
        current_conversation_id = start_conversation()
        return {"response": "Starting fresh sir.", "short_response": "New conversation started.", "actions": [], "steps": [], "memory": ""}
    
    save_message(current_conversation_id, "user", user_input)
    conversation_history.append({"role": "user", "content": user_input})
    if len(conversation_history) > 20:
        conversation_history.pop(0)

    intent, score = get_intent(user_input)
    last_INTENT.append(intent)
    print('*'*100)
    print(f"INTENT: {intent} -> Confidence: {score}")
    print('*'*100)

    # fast path — run tool instantly and feed result to ollama
    text = user_input.lower()
    tool_result = None

    if score > 75:
        if intent == "time":
            tool_result = f"Current time: {datetime.datetime.now().strftime('%I:%M %p on %A %B %d')}"

        elif intent == "weather":
            tool_result = get_weather()

        elif intent == "screenshot":
            take_screenShot()
            tool_result = "Screenshot taken"

        elif intent == "music":
            if any(w in text for w in ["pause", "stop"]):
                tool_result = pause_music()
            elif any(w in text for w in ["next", "skip"]):
                tool_result = next_track()
            elif any(w in text for w in ["previous", "back"]):
                tool_result = previous_track()
            elif any(w in text for w in ["resume", "continue"]):
                tool_result = resume_music()
            elif any(w in text for w in ["volume up", "turn up"]):
                tool_result = set_volume(80)
            elif any(w in text for w in ["volume down", "turn down"]):
                tool_result = set_volume(30)
            elif any(w in text for w in ["what song", "what is playing", "current track"]):
                tool_result = get_current_track()

        elif intent == "notes":
            if any(w in text for w in ["read", "show", "what"]):
                tool_result = read_notes()

    # if fast path got a result feed it to ollama
    if tool_result:
        response = ollama.chat(
            model="llama3.2",
            format="json",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"User said: {user_input}\nTool result: {tool_result}\nGive a natural ZERO style response using this real data."}
            ] + conversation_history
        )
        try:
            result = json.loads(response["message"]["content"])
            save_message(current_conversation_id, "assistant", result["response"])
            conversation_history.append({"role": "assistant", "content": result["response"]})
            return result
        except:
            pass

    # slow path — full ollama
    response = ollama.chat(
        model="llama3.2",
        format="json",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT}
        ] + conversation_history
    )

    reply = response["message"]["content"]

    try:
        result = json.loads(reply)
    except json.JSONDecodeError:
        return None

    # run any actions ollama decided on
    results = take_actions(result)

    # feed action results back if any
    if results:
        results_text = "\n".join([f"{k}: {v}" for k, v in results.items()])
        follow_up = ollama.chat(
            model="llama3.2",
            format="json",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Original request: {user_input}\nTool results:\n{results_text}\nNow give your final response."}
            ]
        )
        try:
            result = json.loads(follow_up["message"]["content"])
        except:
            pass

    save_message(current_conversation_id, "assistant", result["response"])
    conversation_history.append({"role": "assistant", "content": result["response"]})

    return result


def handle_menu(choice):
    if choice == "0":
        print("\n── Conversation List ──")
        print_conversations()
        id = input("Enter ID(enter 'exit' to return to menu):")
        if id.lower() != "exit":
            chat("lets continue this conversaation",id)
        else:
            menu()
        
    elif choice == "1":
        print("\n── Tools ──")
        print("  web_search, get_weather, open_app, play_music,")
        print("  pause_music, next_track, set_timer, save_note,")
        print("  take_screenshot, browser_control, amazon_search")
    elif choice == "2":
        print("\n  Update coming soon sir.")
    elif choice == "3":
        create_demon_thread(train_intent_model())
        print("training model....")
        main()
        
    elif choice == "?":
        print("\n  Type anything to talk to ZERO.")
        print("  Say 'new conversation' to start fresh.")
        print("  Type /? anytime to open this menu.")
        print(" Type /x after a Wrong Intent predection")
        main()

    else:
        print("\n  Unknown option sir.")

def main():
    print('ZERO is booted up')
    while True:
        if SLEEPING:
            user = input('Wake me up: ')
        else:
            user = input('You: ')
        if not user.strip():
            continue
        result = chat(user)
        if result:
            print(f"ZERO: {result['response']}")


if __name__ == "__main__":
    while True:
        try:
            main()
        except KeyboardInterrupt:
            print("ZERO shutting down...")
            break
        except Exception as e:
            print(f"ZERO crashed: {e}")
            print("Restarting in 3 seconds...")
            time.sleep(3)