from pathlib import Path


DEFAULT_FILE = Path(__file__).resolve().parent.parent / "zero_notes.txt"


def append_text_to_file(text, file_path=None):
    target_path = Path(file_path) if file_path else DEFAULT_FILE
    target_path.parent.mkdir(parents=True, exist_ok=True)

    content = text.strip()
    if not content:
        return f"No text provided to save to {target_path.name}."

    if not content.endswith("\n"):
        content = content + "\n"

    with target_path.open("a", encoding="utf-8") as handle:
        handle.write(content)

    return f"Saved text to {target_path.name}."


def handle_text_file_request(user_input):
    text = user_input.lower()

    if ("add" in text or "append" in text or "write" in text or "save" in text) and ("text file" in text or "file" in text):
        content = user_input

        if "to the text file" in text:
            content = user_input.split("to the text file", 1)[0].strip()

        if content.lower().startswith(("add ", "append ", "write ", "save ")):
            content = content.split(" ", 1)[1].strip()

        append_text_to_file(content, str(DEFAULT_FILE))
        return {
            "response": f"I added your text to {DEFAULT_FILE.name}.",
            "short_response": "Text added to file.",
            "actions": [],
            "steps": [],
            "memory": "",
        }

    return None
