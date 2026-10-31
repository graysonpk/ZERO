import sqlite3
from datetime import datetime
import ollama

def init_conversation_db():
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at TEXT,
            ended_at TEXT,
            summary TEXT,
            topic TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER,
            role TEXT,
            content TEXT,
            timestamp TEXT
        )
    """)
    
    conn.commit()
    conn.close()
    print("Conversation DB ready")

init_conversation_db()

def start_conversation():
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO conversations (started_at) VALUES (?)
    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),))
    conversation_id = cursor.lastrowid
    conn.commit()
    conn.close()
    print(f"New conversation started — ID: {conversation_id}")
    return conversation_id



def generate_quick_summary(conversation_id):
    messages = load_conversation(conversation_id)
    if not messages:
        return "empty"
    
    convo_text = "\n".join([f"{m['role']}: {m['content']}" for m in messages[-6:]])
    
    response = ollama.chat(
        model="llama3.2",  # fast small model
        messages=[{
            "role": "user",
            "content": f"Summarize this conversation in one sentence:\n{convo_text}, a very short sentance, about the main topic of the conversation"
        }]
    )
    
    return response["message"]["content"].strip()

def save_message(conversation_id, role, content):
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO messages (conversation_id, role, content, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        conversation_id,
        role,
        content,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    
    # update summary after every message
    summary = generate_quick_summary(conversation_id)
    cursor.execute("""
        UPDATE conversations SET summary = ? WHERE id = ?
    """, (summary, conversation_id))
    
    conn.commit()
    conn.close()


def load_conversation(conversation_id):
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content FROM messages 
        WHERE conversation_id = ?
        ORDER BY timestamp ASC
    """, (conversation_id,))
    rows = cursor.fetchall()
    conn.close()
    
    messages = []
    for role, content in rows:
        messages.append({"role": role, "content": content})
    
    return messages




def end_conversation(conversation_id, summary, topic):
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE conversations 
        SET ended_at = ?, summary = ?, topic = ?
        WHERE id = ?
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        summary,
        topic,
        conversation_id
    ))
    conn.commit()
    conn.close()
    print(f"Conversation {conversation_id} ended — topic: {topic}")

    

def print_conversations():
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, started_at, summary, topic FROM conversations ORDER BY started_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("No conversations yet")
        return
    
    print("\n── Conversations ─────────────────────")
    for id, started_at, summary, topic in rows:
        print(f"  [{id}] {started_at} | {topic or 'no topic'}")
        print(f"       {summary or 'no summary'}")
        print()

import sqlite3
from main import conversation_history
from main import last_INTENT

def reset_all_data():
    conn = sqlite3.connect("zero_conversations.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM conversations")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='messages'")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='conversations'")
    conn.commit()
    conn.close()
    conversation_history.clear()
    last_INTENT.clear()
    print("All conversation data reset to zero")