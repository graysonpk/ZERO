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
load_dotenv()  # reads the .env file
from tools.tools import (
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




# start threads ***********************************************************
    start_context_monitor()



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
║                                      ║
║                                      ║
║                                      ║
╚══════════════════════════════════════╝
""")
    choice = input("  → ").strip()
    return choice





from memory_code import start_conversation,end_conversation,save_message,load_conversation
import ollama
import json

conversation_history = []
current_conversation_id = start_conversation()

SYSTEM_PROMPT = """You are ZERO, a personal AI assistant.
Always respond in this exact JSON format:
{
    "response": "your full response here",
    "short_response": "one sentence version",
    "actions": [],
    "steps": [],
    "memory": ""
}"""

def chat(user_input,ID=None):
    
    global current_conversation_id    
    # menu trigger
    if user_input.strip() == "/?":
        choice = menu()
        handle_menu(choice)
        return None
    if ID:
        current_conversation_id = ID
        messages = load_conversation(ID)
        conversation_history.clear()
        conversation_history.extend(messages[-20:])
    
    # check for new conversation command
    if user_input.lower() in ["new conversation", "start over", "reset"]:
        end_conversation(current_conversation_id, "User ended conversation", "general")
        conversation_history.clear()
        current_conversation_id = start_conversation()
        return {"response": "Starting fresh sir.", "short_response": "New conversation started.", "actions": [], "steps": [], "memory": ""}
    
    # save user message
    save_message(current_conversation_id, "user", user_input)
    
    # add to buffer
    conversation_history.append({"role": "user", "content": user_input})
    
    # keep last 20 messages
    if len(conversation_history) > 20:
        conversation_history.pop(0)
    
    # ask ollama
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
    
    # save assistant message
    save_message(current_conversation_id, "assistant", result["response"])
    
    # add to buffer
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
    elif choice == "?":
        print("\n  Type anything to talk to ZERO.")
        print("  Say 'new conversation' to start fresh.")
        print("  Type /? anytime to open this menu.")
    else:
        print("\n  Unknown option sir.")

def main():
    print('ZERO is booted up')
    while True:
        user = input('Enter: ')
        if not user.strip():
            continue
        result = chat(user)
        if result:
            print(f"ZERO: {result['response']}")

main()