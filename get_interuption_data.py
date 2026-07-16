# generat data
import csv
import random
def choose_correct_action(context):
    # hard no — never interrupt these
    if not context["person_in_room"]:
        return 0
    
    if context["currently_in_event"]:
        return 0
    
    # hard yes — always interrupt these
    if context["has_event_in_15_mins"] and context["person_in_room"]:
        return 1
    
    if context["has_event_in_30_mins"] and context["person_in_room"]:
        return 1
    
    # everything else — wait
    return 0

def generate_context():
    has_event_in_15 = random.choice([0, 1])
    has_event_in_30 = 1 if has_event_in_15 else random.choice([0, 1])
    
    return {
        "hour": random.randint(0, 23),
        "day_of_week": random.randint(0, 6),
        "person_in_room": random.choices([0, 1], weights=[30, 70])[0],
        "music_playing": random.choice([0, 1]),
        "has_event_in_30_mins": has_event_in_30,
        "has_event_in_15_mins": has_event_in_15,
        "currently_in_event": random.choices([0, 1], weights=[80, 20])[0],
        "minutes_until_next_event": random.uniform(0, 999),


    }
with open("rl_training_data.csv", "w", newline="") as f:
    fieldnames = ["hour", "day_of_week", "person_in_room", "music_playing",
                  "has_event_in_30_mins", "has_event_in_15_mins",
                  "currently_in_event", "minutes_until_next_event", "correct_action"]
    
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    
    for _ in range(10000):
        context = generate_context()
        context["correct_action"] = choose_correct_action(context)
        writer.writerow(context)

print("Generated 10000 training examples")

