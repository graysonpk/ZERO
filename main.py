#imports
import pickle
import pyaudio
import wave
import whisper
import os
import importlib.util
import inspect
import sys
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
from tools.file_actions import handle_text_file_request
from ZeroCode import CodeZERO_agent
global TOOLS
file_path = r"C:\Users\grays\Desktop\ZERO\ZERO\Data.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

TOOL_CONFIG = data["TOOLS"]
INFO = data["Info"]
NEW_TOOLS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NewTools")
_dynamic_tool_cache = {}

def _load_dynamic_tools():
    tools = {}
    if not os.path.isdir(NEW_TOOLS_FOLDER):
        return tools

    for filename in sorted(os.listdir(NEW_TOOLS_FOLDER)):
        if not filename.endswith(".py") or filename.startswith("_"):
            continue

        path = os.path.join(NEW_TOOLS_FOLDER, filename)
        try:
            modified_at = os.path.getmtime(path)
            cached = _dynamic_tool_cache.get(path)
            if cached and cached[0] == modified_at:
                module = cached[1]
            else:
                module_name = f"_zero_dynamic_tool_{os.path.splitext(filename)[0]}"
                spec = importlib.util.spec_from_file_location(module_name, path)
                if spec is None or spec.loader is None:
                    print(f"Could not load tool module {path}: no Python module loader")
                    continue
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                try:
                    spec.loader.exec_module(module)
                except Exception:
                    sys.modules.pop(module_name, None)
                    raise
                _dynamic_tool_cache[path] = (modified_at, module)
        except Exception as e:
            print(f"Could not load tools from {path}: {e}")
            continue

        for value in vars(module).values():
            if (
                inspect.isfunction(value)
                and value.__module__ == module.__name__
                and not value.__name__.startswith("_")
            ):
                name = value.__name__
                if name in tools:
                    print(f"Duplicate dynamic tool name '{name}' in {path}; keeping the first.")
                    continue
                tools[name] = value
    return tools

def refresh_tools():
    global TOOLS, SYSTEM_PROMPT

    dynamic_tools = _load_dynamic_tools()
    tools = {}
    for name, function_name in TOOL_CONFIG.items():
        function = globals().get(function_name) or dynamic_tools.get(function_name)
        if callable(function):
            tools[name] = function
        else:
            print(f"Configured tool '{name}' is unavailable: '{function_name}' is not callable.")

    for name, function in dynamic_tools.items():
        if name in tools:
            print(f"Dynamic tool '{name}' conflicts with a configured tool; ignoring it.")
            continue
        tools[name] = function

    TOOLS = tools
    if "SYSTEM_PROMPT" in globals():
        SYSTEM_PROMPT = _build_system_prompt()
    return TOOLS

TOOLS = refresh_tools()
# global stuff
last_INTENT = []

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
    try: 
        def preload_nemotron():
            print("Preloading Nemotron into VRAM...")
            # Sending an empty messages array with keep_alive=-1 loads the model into VRAM indefinitely
            ollama.chat(
                model="qwen2.5:7b",  
                messages=[],
                keep_alive=-1
            )
            print("Nemotron is warm and ready!")
    except:
        print(" ⚠️ Couldn't load qwen2.5:7b ollama model")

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


def menu():
    print("""
╔══════════════════════════════════════╗
║              Z E R O                 ║
║         Personal AI Assistant        ║
╠══════════════════════════════════════╣
║                                      ║
║   ?     Help                         ║
║   0     Memory options               ║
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

def _build_system_prompt():
    tool_descriptions = []
    for name, function in TOOLS.items():
        try:
            signature = str(inspect.signature(function))
        except (TypeError, ValueError):
            signature = "(...)"
        description = inspect.getdoc(function) or "No description provided."
        first_line = description.splitlines()[0]
        tool_descriptions.append(f"- {name}{signature}: {first_line}")

    return """You are ZERO, a personal AI assistant.

You have access to these tools:
""" + "\n".join(tool_descriptions) + """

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
- Put a tool call in actions instead of only saying that you will run it.
- After seeing tool results, immediately request any next tool needed for the same task.
- Do not ask the user to wait or confirm between tool calls.
- If amazon_search fails or reports that Amazon could not be accessed, automatically try google_search with the same product query.
- never break the JSON format"""

SYSTEM_PROMPT = _build_system_prompt()




MAX_TOOL_ROUNDS = 5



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
    if intent in {"coding", "create_tool"}:
        creating_tool = intent == "create_tool"
        result = CodeZERO_agent(user_input, creating_tool)
        if result is None:
            response_text = "I couldn't create a coding plan. Check the coding-agent output for details."
        elif isinstance(result, dict):
            response_text = result.get("summary") or json.dumps(result, ensure_ascii=False)
        else:
            response_text = str(result)

        if creating_tool and result is not None:
            refresh_tools()

        return {
            "response": response_text,
            "short_response": response_text,
            "actions": [],
            "steps": [],
            "memory": "",
        }

        

    # not a fast path command
    return None

import numpy as np
from intent_model import *

import pickle
import numpy as np

def load_intent_model():
    global intent_model, intent_vocab, intent_word_to_index, INTENTS
    with open("intent_model.pkl", "rb") as f:
        model_data = pickle.load(f)

    intent_model = model_data["model"]
    intent_vocab = model_data["vocab"]
    intent_word_to_index = model_data["word_to_index"]
    INTENTS = model_data["intents"]


load_intent_model()

def get_intent(text):
    global last_INTENT
    vector = np.array([convert_sentance(text, intent_vocab, intent_word_to_index)])
    prediction = intent_model.predict(vector)
    confidence = intent_model.predict_proba(vector)
    intent = INTENTS[prediction[0]]
    score = confidence[0][prediction[0]] * 100
    add_to_training_data(text, intent)
    return intent, score


def train_and_reload_intent_model():
    train_intent_model()
    load_intent_model()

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


import json
import ollama

def safe_json_parse(text):
    """Utility to safely extract and parse JSON from model output."""
    try:
        # Strip markdown code blocks if present
        cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except (json.JSONDecodeError, TypeError):
        return None

def chat(user_input, ID=None):
    global current_conversation_id, last_INTENT, conversation_history

    user_text = user_input.strip()
    if not user_text:
        return {"response": "", "status": "empty"}

    refresh_tools()

    # 1. HANDLE SLASH COMMANDS & RESETS FIRST
    if user_text == "/?":
        choice = menu()
        handle_menu(choice)
        return {"response": "Menu closed.", "status": "command"}

    if user_text == "/x":
        last_intent_val = last_INTENT[-1] if last_INTENT else "None"
        print(f"------- Last INTENT is wrong ------\nLast Intent: {last_intent_val}")
        wrongINTENT(user_input)
        print("----------------------------------")
        return {"response": f"Marked intent '{last_intent_val}' as wrong.", "status": "command"}

    if user_text == "/tools":
        for tool in TOOLS:
            print(tool)
        return {"response": "Tools listed.", "status": "command"}

    if user_text == "/new" or user_text.lower() in ["new conversation", "start over", "reset"]:
        print("*" * 100 + "\nStarting new conversation\n" + "*" * 100)
        end_conversation(current_conversation_id, "User ended conversation", "general")
        conversation_history.clear()
        current_conversation_id = start_conversation()
        return {"response": "Starting fresh sir.", "short_response": "New conversation started.", "actions": [], "steps": []}

    # 2. CONTEXT & SESSION SETUP
    if ID and ID != current_conversation_id:
        current_conversation_id = ID
        messages = load_conversation(ID)
        conversation_history.clear()
        conversation_history.extend(messages[-20:])

    # 3. INTERCEPT TEXT FILE REQUESTS
    text_file_result = handle_text_file_request(user_text)
    if text_file_result is not None:
        save_message(current_conversation_id, "assistant", text_file_result["response"])
        conversation_history.append({"role": "assistant", "content": text_file_result["response"]})
        return text_file_result

    # 4. RECORD USER MESSAGE
    save_message(current_conversation_id, "user", user_text)
    conversation_history.append({"role": "user", "content": user_text})
    if len(conversation_history) > 20:
        conversation_history.pop(0)

    # 5. INTENT CLASSIFICATION
    intent, score = get_intent(user_text)
    last_INTENT.append(intent)
    print("*" * 100 + f"\nINTENT: {intent} -> Confidence: {score}\n" + "*" * 100)

    # 6. FAST-PATH DUAL ROUTING (Execute immediately OR synthesize response)
    fast_result = fast_path(intent, user_text)
    if fast_result:
        try:
            take_actions(fast_result)
            tool_data = str(fast_result.get("response", ""))
            
            # Feed tool output to Nemotron for natural phrasing
            response = ollama.chat(
                model="qwen2.5:7b",
                format="json",
                keep_alive=-1,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] 
                         + conversation_history 
                         + [{"role": "system", "content": f"Tool execution result: {tool_data}. Format response naturally."}]
            )
            
            parsed = safe_json_parse(response["message"]["content"])
            final_res = parsed if parsed else fast_result
            
            save_message(current_conversation_id, "assistant", final_res["response"])
            conversation_history.append({"role": "assistant", "content": final_res["response"]})
            return final_res

        except Exception as e:
            print(f"Fast-path execution failed: {e}. Falling back to slow path.")

    # 7. SLOW-PATH (Full LLM Reasoning)
    response = ollama.chat(
        model="qwen2.5:7b",
        format="json",
        keep_alive=-1,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history
    )

    result = safe_json_parse(response["message"]["content"])
    if not result:
        # Fallback if primary model fails JSON schema
        return {"response": "I encountered an error formatting the response.", "actions": []}

    tool_outputs = []
    tool_rounds = 0
    while result.get("actions") and tool_rounds < MAX_TOOL_ROUNDS:
        results = take_actions(result)
        if not results:
            result = {
                "response": "I couldn't run the requested tool action. Check the console for details.",
                "actions": [],
            }
            break

        tool_rounds += 1
        tool_outputs.extend(f"{tool}: {value}" for tool, value in results.items())
        tool_outputs_text = "\n".join(tool_outputs)
        follow_up = ollama.chat(
            model="qwen2.5:7b",
            format="json",
            keep_alive=-1,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Original request: {user_text}\n"
                        f"Tool execution output so far:\n{tool_outputs_text}\n"
                        "If another tool is needed, include it in actions now; otherwise provide the final response."
                    ),
                },
            ]
        )
        follow_parsed = safe_json_parse(follow_up["message"]["content"])
        if not follow_parsed:
            result = {
                "response": "I encountered an error formatting the tool follow-up response.",
                "actions": [],
            }
            break
        result = follow_parsed

    if result.get("actions") and tool_rounds >= MAX_TOOL_ROUNDS:
        tool_outputs_text = "\n".join(tool_outputs)
        final_response = ollama.chat(
            model="qwen2.5:7b",
            format="json",
            keep_alive=-1,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Original request: {user_text}\n"
                        f"Tool execution output:\n{tool_outputs_text}\n"
                        "The automatic tool-call limit was reached. Give the best final response based only on "
                        "the results above, clearly stating if anything remains incomplete. Do not request more tools."
                    ),
                },
            ],
        )
        final_parsed = safe_json_parse(final_response["message"]["content"])
        if final_parsed and not final_parsed.get("actions"):
            result = final_parsed
        else:
            result = {
                "response": "I reached the automatic tool-call limit before finishing the request.",
                "actions": [],
            }

    save_message(current_conversation_id, "assistant", result["response"])
    conversation_history.append({"role": "assistant", "content": result["response"]})

    return result

def handle_menu(choice):
    if choice == "0":
        print("\n── Memory Options ──")
        print("""
    ╔══════════════════════════════════════╗
    ║              Z E R O                 ║
    ║        Memory System Options         ║
    ╠══════════════════════════════════════╣
    ║                                      ║
    ║   ?     Help                         ║
    ║   0     Conversation List            ║
    ║   1     select Conversation          ║
    ║   2     Clear all Memory             ║
    ║   3     Exit                         ║
    ║                                      ║
    ║                                      ║
    ║                                      ║
    ╚══════════════════════════════════════╝
    """)
        choice = input("  → ").strip()
        if choice == "?":
            print("\n  Type anything to talk to ZERO.")
            print("  Say 'new conversation' to start fresh.")
            print("  Type /? anytime to open this menu.")

            print(" Type /x after a Wrong Intent predection")
            main()
        elif choice == "0":
            print_conversations()
            print('*'*100)
        elif choice == "1":
            print('*'*100)
            idx = input('Enter conversation id: ')
            chat('lets countinue this conversation, ask me a follow up question',idx)
            print('*'*100)
        elif choice == "2":
            print('='*20)
            print('DO YOU WANT TO DELEAT MEMORY')
            deleat = input('yes/no:')
            if deleat.lower() == 'yes' or 'y':
                print('deleting memory..')
                reset_all_conversations()
                print('='*100)
                main()
            elif deleat.lower() == 'no' or 'n':
                main()
        elif choice == "3":
            print('Exiting...')
            main()

        else: 
            print("\n  Unknown option sir.")
            
        
    elif choice == "1":
        print("\n── Tools ──")
        print(TOOLS)
        print("  web_search, get_weather, open_app, play_music,")
        print("  pause_music, next_track, set_timer, save_note,")
        print("  take_screenshot, browser_control, amazon_search")
    elif choice == "2":
        print("\n  Update coming soon sir.")
    elif choice == "3":
        create_demon_thread(train_and_reload_intent_model)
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
    boot_system()
    print('ZERO is booted up')
    while True:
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
            print(f"****************ZERO crashed: {e}******************")
            print("Restarting in 3 seconds...")
            time.sleep(3)
