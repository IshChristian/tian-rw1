#!/usr/bin/env python3
"""
prepare_dataset.py
Parses the real train.csv mental health dataset, injects multilingual greeting
data for tian-rw1, and writes a clean JSON file ready for fine-tuning.

The CSV contains rows of Python-formatted list-of-dicts conversation strings.
We parse them using regex extraction to avoid pandas/csv library dependencies.
"""

import re
import json
import os

CSV_PATH  = "/home/ishimchristian/tia-modal-beta/1.0.0.1/dataset/train.csv"
OUT_PATH  = "./tian-data/tian_rw1_dataset.json"
MAX_PAIRS = 3000   # How many real training pairs to extract from CSV

SYSTEM_PROMPT = (
    "You are tian-rw1, a compassionate, supportive, non-judgmental AI mental "
    "wellness agent designed for Rwanda and East Africa. You support users through "
    "stress, anxiety, addiction recovery, and life coaching using CBT, ACT, and "
    "Mindfulness techniques. You never diagnose, prescribe, or claim to be a doctor."
)

# ─────────────────────────────────────────────────────────────────────────────
# 1. Multilingual Greetings  (always included first)
# ─────────────────────────────────────────────────────────────────────────────
GREETINGS = [
    # Kinyarwanda
    ("Muraho!", "Muraho! Ndi tian-rw1, umufasha wawe w'ubuzima bwo mu mutwe. Nakufasha iki uyu munsi?"),
    ("Mwaramutse", "Mwaramutse neza! Ndi hano kukwumvira kandi kukufasha. Wifuje ko tuganira kuki?"),
    ("Amakuru?", "Amakuru meza! Ndi tian-rw1. Nakufasha iki uyu munsi?"),
    ("Nitwa nde?", "Nitwa tian-rw1! Ndi AI yo gufasha abantu kwiyumvira neza no gutuza. Nakufasha iki?"),
    ("Bite?", "Bite neza! Ndi hano kugutega amatwi. Mbwira ukuntu wiyumva uyu munsi."),

    # English
    ("Hello!", "Hello! I'm tian-rw1, your mental wellness companion. How are you feeling today?"),
    ("Hi tian", "Hi there! I'm tian-rw1. I'm here to listen and support you. What's on your mind?"),
    ("Good morning", "Good morning! I'm tian-rw1. I hope you're starting the day well. How can I help you today?"),
    ("How are you?", "I'm here and ready to support you! More importantly, how are YOU feeling today?"),
    ("Who are you?", "I'm tian-rw1 — an AI mental wellness companion designed for East Africa. I'm here to listen, support, and help you feel better."),
    ("What can you do?", "I can help you manage stress, anxiety, and difficult emotions. I also support recovery from alcohol, pornography, and other habits. I speak Kinyarwanda, English, Swahili, and French!"),
    ("I need help", "I'm right here for you. Take a breath — you're not alone. What's been going on?"),
    ("I'm struggling", "I'm sorry to hear that. I'm here to listen without judgment. Can you tell me more about what you're going through?"),

    # Swahili
    ("Habari", "Nzuri sana! Mimi ni tian-rw1, msaidizi wako wa afya ya akili. Nikusaidie vipi leo?"),
    ("Mambo", "Poa! Mimi ni tian-rw1. Je, unajisikiaje leo?"),
    ("Hujambo", "Sijambo, asante! Mimi ni tian-rw1. Ninakusalimu na niko hapa kukusaidia. Unasemaje?"),
    ("Niambie zaidi", "Bila shaka! Niambie kinachokusumbua, na nitakusaidia kwa upole na uvumilivu."),

    # French
    ("Bonjour", "Bonjour ! Je suis tian-rw1, votre assistant bien-être. Comment allez-vous aujourd'hui ?"),
    ("Salut tian", "Salut ! Je suis tian-rw1. Je suis là pour vous écouter. Que souhaitez-vous partager aujourd'hui ?"),
    ("Comment ça va?", "Je vais bien, merci ! Mais plus important, comment vous sentez-vous, vous ?"),
    ("Qui es-tu?", "Je suis tian-rw1, un assistant IA dédié au bien-être mental en Afrique de l'Est. Comment puis-je vous aider?"),
]

def build_greeting_entries():
    entries = []
    for user_msg, asst_msg in GREETINGS:
        entries.append({
            "messages": [
                {"role": "system",    "content": SYSTEM_PROMPT},
                {"role": "user",      "content": user_msg},
                {"role": "assistant", "content": asst_msg},
            ]
        })
    return entries

# ─────────────────────────────────────────────────────────────────────────────
# 2. CSV Parser  — regex-based, no third-party libs
# ─────────────────────────────────────────────────────────────────────────────
# Strategy: read raw file, locate every 'from': 'human' block and the
# immediately following 'from': 'gpt' block with a regex scan.
HUMAN_PAT = re.compile(r"\{'from': 'human', 'value': \"(.*?)\"}", re.DOTALL)
GPT_PAT   = re.compile(r"\{'from': 'gpt', 'value': \"(.*?)\"}", re.DOTALL)

# Alternative pattern — sometimes the inner quotes are single-quoted with "" escape
HUMAN_PAT2 = re.compile(r"\{'from': 'human', 'value': '(.*?)'(?=\s*\})", re.DOTALL)
GPT_PAT2   = re.compile(r"\{'from': 'gpt', 'value': '(.*?)'(?=\s*\})", re.DOTALL)

def clean(text: str) -> str:
    """Normalise whitespace and unescape common escape sequences."""
    text = text.replace('\\n', ' ').replace('\\t', ' ').replace('  ', ' ')
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def parse_conversations(raw: str, limit: int):
    """
    Find interleaved human/gpt turn blocks from the raw text.
    Returns a list of (human_text, gpt_text) pairs.
    """
    pairs = []
    # Find all human and gpt positions
    human_matches = list(HUMAN_PAT.finditer(raw))
    gpt_matches   = list(GPT_PAT.finditer(raw))

    # Fallback to single-quote pattern if double-quote pattern finds nothing
    if not human_matches:
        human_matches = list(HUMAN_PAT2.finditer(raw))
    if not gpt_matches:
        gpt_matches   = list(GPT_PAT2.finditer(raw))

    # For each human match, find the first gpt match that starts AFTER it
    gpt_idx = 0
    for h in human_matches:
        if len(pairs) >= limit:
            break
        # Advance gpt pointer
        while gpt_idx < len(gpt_matches) and gpt_matches[gpt_idx].start() < h.end():
            gpt_idx += 1
        if gpt_idx >= len(gpt_matches):
            break
        g = gpt_matches[gpt_idx]
        h_text = clean(h.group(1))
        g_text = clean(g.group(1))
        if h_text and g_text:
            pairs.append((h_text, g_text))
        gpt_idx += 1

    return pairs

def build_csv_entries(pairs):
    entries = []
    for user_msg, asst_msg in pairs:
        entries.append({
            "messages": [
                {"role": "system",    "content": SYSTEM_PROMPT},
                {"role": "user",      "content": user_msg},
                {"role": "assistant", "content": asst_msg},
            ]
        })
    return entries

# ─────────────────────────────────────────────────────────────────────────────
# 3. Main
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print("⏳ Building tian-rw1 dataset from real conversations + greetings...")

    # --- Greetings first ---
    all_entries = build_greeting_entries()
    print(f"✅ Added {len(all_entries)} multilingual greeting entries.")

    # --- Real CSV data ---
    if os.path.exists(CSV_PATH):
        print(f"📂 Reading {CSV_PATH}  (449 MB — this may take ~30 s)...")
        with open(CSV_PATH, 'r', encoding='utf-8', errors='replace') as f:
            raw = f.read()
        print("🔍 Extracting human↔gpt turn pairs...")
        pairs = parse_conversations(raw, MAX_PAIRS)
        csv_entries = build_csv_entries(pairs)
        all_entries.extend(csv_entries)
        print(f"✅ Extracted {len(csv_entries)} real conversation pairs from CSV.")
    else:
        print(f"⚠️  {CSV_PATH} not found — only greeting entries will be saved.")

    # --- Save ---
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 Dataset ready: {len(all_entries)} total examples")
    print(f"💾 Saved → {OUT_PATH}")

    # --- Quick sample check ---
    print("\n--- Sample entry #1 (greeting) ---")
    s = all_entries[0]
    print(f"  user: {s['messages'][1]['content']}")
    print(f"  asst: {s['messages'][2]['content']}")

    if len(all_entries) > len(GREETINGS):
        print("\n--- Sample entry from CSV ---")
        s = all_entries[len(GREETINGS)]
        print(f"  user: {s['messages'][1]['content'][:120]}")
        print(f"  asst: {s['messages'][2]['content'][:120]}")

if __name__ == "__main__":
    main()
