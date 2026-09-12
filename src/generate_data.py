import json
import random
from datetime import datetime, timedelta
from pathlib import Path


# ============================================================
# CONFIG
# ============================================================

SEED = 42
random.seed(SEED)

NUM_MESSAGES = 5000

PARTICIPANTS = [
    "Rahul",
    "Priya",
    "Aman",
    "Neha",
    "Rohit",
    "Ankit",
    "Sneha",
    "Vikas",
]

START_DATE = datetime(2026, 3, 1, 8, 0)
END_DATE = datetime(2026, 8, 31, 23, 30)

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "chat.jsonl"


# ============================================================
# BACKGROUND MESSAGE DATA
# ============================================================

HINGLISH_MESSAGES = [
    "bhai kal kya plan hai?",
    "kya scene hai?",
    "haan bhai",
    "okay done",
    "kal milte hain",
    "aaj ka kya plan?",
    "bro ye wala better lagra",
    "thoda wait kar",
    "haan dekhte hain",
    "main aa jaunga",
    "kitne baje?",
    "5 min me aa raha",
    "bhai kaha ho?",
    "ghar pahuch gaya",
    "lol 😂",
    "same yaar",
    "true",
    "exactly",
    "haan sahi hai",
    "nahi bhai possible nahi",
    "kal kar lenge",
    "abhi busy hu",
    "ek sec",
    "ruk",
    "send kar",
    "mil gaya",
    "thanks bro",
    "kuch bhi 😂",
    "ye toh sahi hai",
    "mujhe nahi pata",
    "dekhte hain kya hota hai",
    "chill kar",
    "tension mat le",
    "scene sorted",
    "bhai seriously?",
    "accha",
    "hmm",
    "haan haan",
    "done 👍",
    "perfect",
]

ENGLISH_MESSAGES = [
    "What time are we meeting?",
    "I will join in a few minutes.",
    "Can someone send the notes?",
    "That sounds good.",
    "I think this is better.",
    "Let me check.",
    "Give me five minutes.",
    "I am almost there.",
    "Anyone free tonight?",
    "We should probably do this tomorrow.",
    "That works for me.",
    "I agree.",
    "Not sure about that.",
    "Can we move this to tomorrow?",
    "Looks good to me.",
    "Thanks!",
    "Got it.",
    "Okay.",
    "Sure.",
    "Absolutely.",
    "Maybe later.",
    "I will check and update.",
    "This should work.",
    "Let's discuss this tomorrow.",
    "Can you send that again?",
]

TYPOS = [
    "haan bhai donee",
    "kal milte h",
    "kya sceene hai",
    "main aa rha hu",
    "budget dekhna padega",
    "ye better lg rha",
    "kaha ja rhe ho",
    "wait kr",
    "abhi dekhta hu",
    "confirm nhi hai",
]

SHORT_MESSAGES = [
    "haan",
    "nah",
    "done",
    "okay",
    "sure",
    "lol",
    "hmm",
    "yep",
    "nope",
    "true",
    "same",
    "exactly",
    "nice",
    "cool",
    "great",
]

MEDIA_MESSAGES = [
    "<image omitted>",
    "<video omitted>",
    "<document omitted>",
    "<audio omitted>",
]

FORWARDED_MESSAGES = [
    "Forwarded message: Tomorrow's weather may be cloudy.",
    "Forwarded message: College will remain closed tomorrow.",
    "Forwarded message: Check out this interesting article.",
    "Forwarded message: Sale starts tomorrow.",
    "Forwarded message: Traffic advisory for the weekend.",
]


# ============================================================
# RANDOM TIMESTAMP GENERATION
# ============================================================

def random_timestamp():
    """Generate a random timestamp within the six-month period."""

    total_seconds = int((END_DATE - START_DATE).total_seconds())

    random_seconds = random.randint(0, total_seconds)

    timestamp = START_DATE + timedelta(seconds=random_seconds)

    return timestamp


# ============================================================
# RANDOM MESSAGE GENERATOR
# ============================================================

def generate_random_message():
    roll = random.random()

    if roll < 0.08:
        return random.choice(SHORT_MESSAGES)

    if roll < 0.15:
        return random.choice(MEDIA_MESSAGES)

    if roll < 0.20:
        return random.choice(FORWARDED_MESSAGES)

    if roll < 0.35:
        return random.choice(TYPOS)

    if roll < 0.68:
        return random.choice(HINGLISH_MESSAGES)

    return random.choice(ENGLISH_MESSAGES)


# ============================================================
# DECISION THREAD 1 — MANALI TRIP
# ============================================================

TRIP_THREAD = [
    ("Rahul", "guys June me kahi chale?"),
    ("Priya", "yes please 😭"),
    ("Aman", "main ready hu"),
    ("Neha", "budget pe depend karega"),
    ("Rohit", "Goa chale?"),
    ("Priya", "Goa expensive padega"),
    ("Vikas", "mountains better"),
    ("Sneha", "Manali?"),
    ("Ankit", "Manali sounds good"),
    ("Rahul", "haan but travel ka kya scene"),
    ("Aman", "bus se ja sakte hain"),
    ("Neha", "hotel expensive nahi hona chahiye"),
    ("Priya", "maine kuch options dekhe hain"),
    ("Rohit", "send karo"),
    ("Priya", "ek min"),
    ("Priya", "ye wala decent hai"),
    ("Vikas", "location achi hai"),
    ("Sneha", "photos bhi sahi hain"),
    ("Ankit", "price kitna hai?"),
    ("Priya", "around 1800 per night"),
    ("Aman", "per person ya room?"),
    ("Priya", "room"),
    ("Rahul", "that's manageable"),
    ("Neha", "dates decide karo pehle"),
    ("Rohit", "18-22 June?"),
    ("Aman", "18 works"),
    ("Sneha", "19 better for me"),
    ("Vikas", "I can do 18"),
    ("Ankit", "same"),
    ("Priya", "18-22 sabke liye chalega?"),
    ("Rahul", "yes"),
    ("Neha", "works"),
    ("Aman", "done"),
    ("Rohit", "mere liye bhi okay"),
    ("Sneha", "fine"),
    ("Vikas", "yes"),
    ("Ankit", "works"),
    ("Rahul", "toh Manali final karte hain guys"),
    ("Priya", "DONE 😂"),
    ("Aman", "finally"),
    ("Neha", "booking kab?"),
    ("Rahul", "aaj raat karte hain"),
]


# ============================================================
# DECISION THREAD 2 — PROJECT DATABASE
# ============================================================

DATABASE_THREAD = [
    ("Aman", "project ke liye database decide karna hai"),
    ("Rahul", "MongoDB use kar le?"),
    ("Priya", "data kaafi relational hai"),
    ("Neha", "Postgres better nahi hoga?"),
    ("Rohit", "I think SQL makes more sense"),
    ("Ankit", "queries complex hone wali hain"),
    ("Sneha", "Mongo me bhi ho jayega"),
    ("Vikas", "but relations messy ho sakte hain"),
    ("Aman", "performance ka kya?"),
    ("Priya", "Postgres should be enough"),
    ("Rahul", "deployment easy hai"),
    ("Neha", "Railway pe dono available hain"),
    ("Rohit", "cost bhi almost same"),
    ("Ankit", "schema stable rahega"),
    ("Sneha", "then SQL sounds safer"),
    ("Vikas", "agreed"),
    ("Aman", "kisi ko Mongo strongly chahiye?"),
    ("Rahul", "not really"),
    ("Priya", "Postgres rakhte hain"),
    ("Neha", "yes"),
    ("Rohit", "done"),
    ("Ankit", "final then"),
    ("Aman", "okay Postgres"),
    ("Sneha", "works"),
]


# ============================================================
# DECISION THREAD 3 — BIRTHDAY / EVENT
# ============================================================

EVENT_THREAD = [
    ("Sneha", "birthday ka kuch plan karna hai"),
    ("Priya", "restaurant chale?"),
    ("Rahul", "which one?"),
    ("Aman", "CP side me kuch dekhte hain"),
    ("Neha", "waha parking issue hota hai"),
    ("Rohit", "Saket better maybe"),
    ("Vikas", "too far for some people"),
    ("Ankit", "central location better"),
    ("Sneha", "koi cafe suggest karo"),
    ("Priya", "Blue Door kaisa hai?"),
    ("Rahul", "reviews ache hain"),
    ("Aman", "menu dekha?"),
    ("Priya", "haan decent hai"),
    ("Neha", "price range?"),
    ("Priya", "around 900 per person"),
    ("Rohit", "manageable"),
    ("Vikas", "location convenient hai"),
    ("Ankit", "timing?"),
    ("Sneha", "Saturday 7 PM"),
    ("Rahul", "works"),
    ("Aman", "same"),
    ("Neha", "yes"),
    ("Rohit", "fine"),
    ("Vikas", "done"),
    ("Ankit", "Saturday works"),
    ("Sneha", "toh Blue Door final?"),
    ("Priya", "yes final"),
    ("Rahul", "book kar deta hu"),
]


# ============================================================
# BUILD CHAT
# ============================================================

def build_chat():

    messages = []

    # --------------------------------------------------------
    # Generate background messages
    # --------------------------------------------------------

    for i in range(NUM_MESSAGES - len(TRIP_THREAD)
                   - len(DATABASE_THREAD)
                   - len(EVENT_THREAD)):

        timestamp = random_timestamp()
        sender = random.choice(PARTICIPANTS)
        text = generate_random_message()

        messages.append({
            "id": i + 1,
            "timestamp": timestamp.isoformat(),
            "sender": sender,
            "text": text,
            "thread_id": None
        })

    # --------------------------------------------------------
    # Add the three important threads
    # --------------------------------------------------------

    # Place them at fixed positions in the corpus.
    #
    # We don't simply append them at the end because we want
    # them to look like normal conversations buried in the chat.

    important_threads = [
        ("trip_decision", TRIP_THREAD, 1700),
        ("database_decision", DATABASE_THREAD, 3000),
        ("event_decision", EVENT_THREAD, 4200),
    ]

    for thread_id, thread, start_id in important_threads:

        # Use a realistic timestamp for each thread.
        base_timestamp = random_timestamp()

        for offset, (sender, text) in enumerate(thread):

            message_id = start_id + offset

            timestamp = base_timestamp + timedelta(
                minutes=offset * random.randint(1, 5)
            )

            messages.append({
                "id": message_id,
                "timestamp": timestamp.isoformat(),
                "sender": sender,
                "text": text,
                "thread_id": thread_id
            })

    # --------------------------------------------------------
    # Sort chronologically
    # --------------------------------------------------------

    messages.sort(key=lambda x: x["timestamp"])

    # --------------------------------------------------------
    # Reassign IDs after sorting
    #
    # IMPORTANT:
    # The original thread IDs are preserved separately.
    # --------------------------------------------------------

    for new_id, message in enumerate(messages, start=1):
        message["id"] = new_id

    return messages


# ============================================================
# SAVE
# ============================================================

def save_chat(messages):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

        for message in messages:
            f.write(json.dumps(message, ensure_ascii=False) + "\n")

    print("=" * 60)
    print("CHAT DATASET GENERATED")
    print("=" * 60)
    print(f"Messages     : {len(messages)}")
    print(f"Participants : {len(PARTICIPANTS)}")
    print(f"Output       : {OUTPUT_FILE}")
    print(f"Seed         : {SEED}")
    print("=" * 60)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    chat = build_chat()

    save_chat(chat)