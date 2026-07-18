import importlib.util
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Stub external dependencies that are not needed for the sleep logic.
for module_name in ["pyaudio", "wave", "whisper", "ollama", "dotenv", "pynput", "cv2", "ultralytics", "numpy"]:
    if module_name not in sys.modules:
        sys.modules[module_name] = types.ModuleType(module_name)

sys.modules["pynput"].keyboard = types.SimpleNamespace()
sys.modules["dotenv"].load_dotenv = lambda *args, **kwargs: None
sys.modules["ollama"].chat = lambda *args, **kwargs: {"message": {"content": "{}"}}

sys.modules["ultralytics"] = types.ModuleType("ultralytics")
sys.modules["ultralytics"].YOLO = lambda *args, **kwargs: None

# Avoid importing the full sklearn/scipy stack just to test the sleep logic.
class _DummyModel:
    def predict(self, *args, **kwargs):
        return [0]

    def predict_proba(self, *args, **kwargs):
        return [[1.0]]

sys.modules["sklearn"] = types.ModuleType("sklearn")
sys.modules["sklearn"].__version__ = "0.0"
sys.modules["sklearn"].dummy = types.SimpleNamespace(DummyClassifier=lambda *args, **kwargs: _DummyModel())

# Stub tools modules and their imports.
tools_pkg = types.ModuleType("tools")
tools_pkg.__path__ = []
sys.modules["tools"] = tools_pkg

tools_mod = types.ModuleType("tools.tools")
tools_mod.open_app = lambda *args, **kwargs: None
tools_mod.web_search = lambda *args, **kwargs: None
tools_mod.get_weather = lambda *args, **kwargs: None
tools_mod.play_music = lambda *args, **kwargs: None
tools_mod.pause_music = lambda *args, **kwargs: None
tools_mod.resume_music = lambda *args, **kwargs: None
tools_mod.next_track = lambda *args, **kwargs: None
tools_mod.previous_track = lambda *args, **kwargs: None
tools_mod.set_volume = lambda *args, **kwargs: None
tools_mod.get_current_track = lambda *args, **kwargs: None
tools_mod.set_timer = lambda *args, **kwargs: None
tools_mod.save_note = lambda *args, **kwargs: None
tools_mod.read_notes = lambda *args, **kwargs: None
tools_mod.take_screenShot = lambda *args, **kwargs: None
tools_mod.anilize_screenshot = lambda *args, **kwargs: None
tools_mod.run_code = lambda *args, **kwargs: None
tools_mod.start_browser = lambda *args, **kwargs: None
tools_mod.open_url = lambda *args, **kwargs: None
tools_mod.google_search = lambda *args, **kwargs: None
tools_mod.get_page_text = lambda *args, **kwargs: None
tools_mod.click_element = lambda *args, **kwargs: None
tools_mod.fill_input = lambda *args, **kwargs: None
tools_mod.scroll_page = lambda *args, **kwargs: None
tools_mod.close_browser = lambda *args, **kwargs: None
tools_mod.take_browser_screenshot = lambda *args, **kwargs: None
tools_mod.amazon_search = lambda *args, **kwargs: None
sys.modules["tools.tools"] = tools_mod

calendar_mod = types.ModuleType("tools.Calender")
calendar_mod.get_calendar_service = lambda: None
calendar_mod.get_events = lambda: []
calendar_mod.add_event = lambda *args, **kwargs: None
calendar_mod.parse_calendar_features = lambda events: {
    "minutes_until_next_grayson_event": 999,
    "minutes_until_any_event": 999,
    "grayson_events_today": 0,
    "total_events_today": 0,
    "has_event_in_30_mins": 0,
    "has_event_in_15_mins": 0,
    "currently_in_event": 0,
    "next_grayson_event_name": "",
}
sys.modules["tools.Calender"] = calendar_mod

# Stub memory and intent modules so importing main.py stays lightweight.
memory_mod = types.ModuleType("memory_code")
memory_mod.print_conversations = lambda: None
memory_mod.start_conversation = lambda: 1
memory_mod.end_conversation = lambda *args, **kwargs: None
memory_mod.save_message = lambda *args, **kwargs: None
memory_mod.load_conversation = lambda *args, **kwargs: []
sys.modules["memory_code"] = memory_mod

intent_model_mod = types.ModuleType("intent_model")
intent_model_mod.add_to_training_data = lambda *args, **kwargs: None
intent_model_mod.INTENTS = ["general"]
intent_model_mod.convert_sentance = lambda *args, **kwargs: []
sys.modules["intent_model"] = intent_model_mod

spec = importlib.util.spec_from_file_location("main", ROOT / "main.py")
module = importlib.util.module_from_spec(spec)
sys.modules["main"] = module
spec.loader.exec_module(module)


def test_sleep_mode_and_wakeup():
    module.SLEEPING = False
    module.last_message_time = 0

    assert module.should_sleep() is True

    module.sleepMode()
    assert module.SLEEPING is True

    module.wake_up()
    assert module.SLEEPING is False
