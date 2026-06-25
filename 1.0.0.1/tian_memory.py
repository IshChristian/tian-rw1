#!/usr/bin/env python3
"""
tian_memory.py
Long-term Memory System with User Consent and natural language controls for tian-rw1.
Supports Profile data, Mental Wellness History, Behavior tracking (streaks), and memory commands.
"""

import os
import json
import re
from datetime import datetime

MEMORIES_FILE = "./tian-data/tian_user_memories.json"

class TianMemorySystem:
    def __init__(self, user_id="default_user"):
        self.user_id = user_id
        os.makedirs("./tian-data", exist_ok=True)
        self.load_memories()

    def load_memories(self):
        """Loads memory state from local storage or sets up initial state."""
        if os.path.exists(MEMORIES_FILE):
            try:
                with open(MEMORIES_FILE, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"⚠️ Error loading memories: {e}, initializing empty.")
                self.data = {}
        else:
            self.data = {}

        # Guarantee defaults for the current user
        if self.user_id not in self.data:
            self.data[self.user_id] = {
                'consent': True,  # Memory active by default, controllable by user
                'profile': {
                    'name': None,
                    'age_range': None,
                    'language': None,
                    'goals': [],
                    'challenges': [],
                    'interests': []
                },
                'wellness_history': {
                    'mood_patterns': [],  # list of dicts: {'date': str, 'mood': str}
                    'reflections': []      # list of dicts: {'date': str, 'text': str}
                },
                'behavior_tracking': {
                    'alcohol_recovery_streak': 0,
                    'pornography_recovery_streak': 0,
                    'masturbation_recovery_streak': 0,
                    'habit_streaks': {},   # e.g., {'exercise': 4, 'sleep_early': 2}
                    'daily_check_ins': [], # list of check-in records
                    'sleep_patterns': [],  # list of sleep hours
                    'study_habits': []
                },
                'custom_facts': []        # list of strings the user explicitly told us to remember
            }

    def save_memories(self):
        """Saves memory state to file."""
        # If user has withdrawn consent, clear sensitive fields before saving
        if not self.data[self.user_id]['consent']:
            self.clear_all_memories(preserve_consent=True)
            
        with open(MEMORIES_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def set_consent(self, consent: bool):
        """Enable or disable memory storage."""
        self.data[self.user_id]['consent'] = consent
        if not consent:
            self.clear_all_memories(preserve_consent=True)
        self.save_memories()
        return f"Consent updated. Memory storage is now {'ENABLED' if consent else 'DISABLED and all past memories have been deleted'}."

    def clear_all_memories(self, preserve_consent=True):
        """Wipes all custom facts, streaks, profile details, and history."""
        consent_val = self.data[self.user_id]['consent']
        self.data[self.user_id] = {
            'consent': consent_val if preserve_consent else True,
            'profile': {'name': None, 'age_range': None, 'language': None, 'goals': [], 'challenges': [], 'interests': []},
            'wellness_history': {'mood_patterns': [], 'reflections': []},
            'behavior_tracking': {'alcohol_recovery_streak': 0, 'pornography_recovery_streak': 0, 'masturbation_recovery_streak': 0, 'habit_streaks': {}, 'daily_check_ins': [], 'sleep_patterns': [], 'study_habits': []},
            'custom_facts': []
        }
        self.save_memories()
        return "All memories and tracking data have been completely deleted."

    def process_memory_command(self, text: str) -> dict:
        """
        Parses text for explicit memory instructions:
        - 'Remember this: [fact]' or 'Remember [fact]'
        - 'Forget this' or 'Forget [fact]'
        - 'What do you remember about me?'
        - 'Delete all memories' or 'Forget all memories'
        
        Returns a dict: {'is_command': bool, 'response': str}
        """
        text_lower = text.lower().strip()
        user_mem = self.data[self.user_id]

        # 1. Delete all memories
        if any(cmd in text_lower for cmd in ["delete all memories", "delete my memories", "forget all memories", "delete memories", "kurimbura urwibutso", "futa kumbukumbu zote"]):
            resp = self.clear_all_memories()
            return {'is_command': True, 'response': resp}

        # 2. Consent switches
        if any(cmd in text_lower for cmd in ["stop remembering", "disable memory", "hagarika kwibuka", "acha kukumbuka"]):
            resp = self.set_consent(False)
            return {'is_command': True, 'response': resp}
        if any(cmd in text_lower for cmd in ["enable memory", "you can remember", "tangira kwibuka", "anza kukumbuka"]):
            resp = self.set_consent(True)
            return {'is_command': True, 'response': resp}

        # 3. Memory Retrieval query
        if any(cmd in text_lower for cmd in ["what do you remember about me", "what do you know about me", "uribuka iki kuri njye", "unakumbuka nini kunihusu"]):
            if not user_mem['consent']:
                return {'is_command': True, 'response': "I currently have memory tracking disabled at your request. Tell me 'Enable memory' if you'd like me to start remembering details."}
            
            # Construct a summary of what is remembered
            summary_parts = []
            profile = user_mem['profile']
            if profile['name']:
                summary_parts.append(f"Name: {profile['name']}")
            if profile['language']:
                summary_parts.append(f"Preferred Language: {profile['language']}")
            if profile['goals']:
                summary_parts.append(f"Goals: {', '.join(profile['goals'])}")
            if profile['challenges']:
                summary_parts.append(f"Challenges: {', '.join(profile['challenges'])}")
            
            # Custom facts
            if user_mem['custom_facts']:
                summary_parts.append("Specific facts saved:")
                for idx, fact in enumerate(user_mem['custom_facts']):
                    summary_parts.append(f"  - {fact}")
            
            # Streaks
            streaks = user_mem['behavior_tracking']
            active_streaks = []
            if streaks['alcohol_recovery_streak'] > 0:
                active_streaks.append(f"Alcohol recovery: {streaks['alcohol_recovery_streak']} days")
            if streaks['pornography_recovery_streak'] > 0:
                active_streaks.append(f"Pornography recovery: {streaks['pornography_recovery_streak']} days")
            if streaks['masturbation_recovery_streak'] > 0:
                active_streaks.append(f"Masturbation recovery: {streaks['masturbation_recovery_streak']} days")
            for habit, val in streaks['habit_streaks'].items():
                active_streaks.append(f"{habit}: {val} days")
                
            if active_streaks:
                summary_parts.append(f"Active streaks: {', '.join(active_streaks)}")

            if not summary_parts:
                return {'is_command': True, 'response': "I don't have any specific profile details or facts stored in my memory yet. You can tell me things like 'Remember my name is Keza' or 'Remember I am trying to build a study habit.'"}
            
            response = "Here is what I remember about you with your consent:\n" + "\n".join(summary_parts)
            return {'is_command': True, 'response': response}

        # 4. "Remember this: [fact]" or "Remember [fact]"
        remember_match = re.match(r'(?:remember this[:]?|remember|ibuka ibi[:]?|ibuka|kumbuka hili[:]?|kumbuka)\s+(.*)', text, re.IGNORECASE)
        if remember_match:
            fact = remember_match.group(1).strip()
            if not user_mem['consent']:
                return {'is_command': True, 'response': "I cannot save that fact because memory storage is currently disabled. Say 'Enable memory' if you'd like to turn it on."}
            
            # Simple rule-based extraction for name, age, etc.
            name_match = re.match(r"(?:my name is|izina ryanjye ni|jina langu ni|je m'appelle)\s+(\w+)", fact, re.IGNORECASE)
            if name_match:
                extracted_name = name_match.group(1).capitalize()
                user_mem['profile']['name'] = extracted_name
                self.save_memories()
                return {'is_command': True, 'response': f"Got it! I will remember that your name is {extracted_name}."}
            
            # General fact saving
            if fact not in user_mem['custom_facts']:
                user_mem['custom_facts'].append(fact)
                self.save_memories()
                return {'is_command': True, 'response': f"I have saved that in my memory: \"{fact}\"."}
            else:
                return {'is_command': True, 'response': "I already remember that!"}

        # 5. "Forget this: [fact]" or "Forget [fact]"
        forget_match = re.match(r'(?:forget this[:]?|forget|ibagirwa ibi[:]?|ibagirwa|sahau hili[:]?|sahau)\s+(.*)', text, re.IGNORECASE)
        if forget_match:
            fact_to_forget = forget_match.group(1).strip().lower()
            original_len = len(user_mem['custom_facts'])
            # Filter out matches
            user_mem['custom_facts'] = [f for f in user_mem['custom_facts'] if fact_to_forget not in f.lower()]
            
            # Also check if user wants to forget name
            if "my name" in fact_to_forget or "izina ryanjye" in fact_to_forget or "jina langu" in fact_to_forget:
                user_mem['profile']['name'] = None
                self.save_memories()
                return {'is_command': True, 'response': "I have forgotten your name as requested."}

            if len(user_mem['custom_facts']) < original_len:
                self.save_memories()
                return {'is_command': True, 'response': f"Okay, I have forgotten references to \"{forget_match.group(1)}\"."}
            else:
                return {'is_command': True, 'response': "I couldn't find a matching fact in my memory to forget."}

        return {'is_command': False, 'response': None}

    def add_mood_entry(self, mood: str):
        """Logs a mood entry for pattern tracking."""
        if not self.data[self.user_id]['consent']:
            return
        entry = {
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'mood': mood
        }
        self.data[self.user_id]['wellness_history']['mood_patterns'].append(entry)
        self.save_memories()

    def update_streak(self, category: str, increment: bool = True):
        """Updates recovery or habit streaks."""
        if not self.data[self.user_id]['consent']:
            return
        
        tracking = self.data[self.user_id]['behavior_tracking']
        if category == 'alcohol':
            tracking['alcohol_recovery_streak'] = tracking['alcohol_recovery_streak'] + 1 if increment else 0
        elif category == 'pornography':
            tracking['pornography_recovery_streak'] = tracking['pornography_recovery_streak'] + 1 if increment else 0
        elif category == 'masturbation':
            tracking['masturbation_recovery_streak'] = tracking['masturbation_recovery_streak'] + 1 if increment else 0
        else:
            current = tracking['habit_streaks'].get(category, 0)
            tracking['habit_streaks'][category] = current + 1 if increment else 0
            
        self.save_memories()

    def get_context_for_llm(self) -> str:
        """Generates a brief summary context prompt to feed to the LLM system."""
        user_mem = self.data[self.user_id]
        if not user_mem['consent']:
            return ""

        context_lines = ["[USER MEMORY SUMMARY]"]
        profile = user_mem['profile']
        if profile['name']:
            context_lines.append(f"- User Name: {profile['name']}")
        if profile['goals']:
            context_lines.append(f"- Goals: {', '.join(profile['goals'])}")
        
        # Add active streaks
        streaks = user_mem['behavior_tracking']
        streak_details = []
        if streaks['alcohol_recovery_streak'] > 0:
            streak_details.append(f"Alcohol Sobriety: {streaks['alcohol_recovery_streak']} days")
        if streaks['pornography_recovery_streak'] > 0:
            streak_details.append(f"Pornography Sobriety: {streaks['pornography_recovery_streak']} days")
        if streaks['masturbation_recovery_streak'] > 0:
            streak_details.append(f"Masturbation Sobriety: {streaks['masturbation_recovery_streak']} days")
            
        if streak_details:
            context_lines.append(f"- Active Streaks: {', '.join(streak_details)}")
            
        # Add custom facts
        if user_mem['custom_facts']:
            context_lines.append("- Remembered Facts:")
            for fact in user_mem['custom_facts'][:5]: # Limit to top 5 for length
                context_lines.append(f"  * {fact}")
                
        if len(context_lines) == 1:
            return "" # No memories yet
            
        return "\n".join(context_lines) + "\n"

if __name__ == "__main__":
    memory = TianMemorySystem("test_user_01")
    print("Testing command: 'Remember my name is Ganza'")
    print(memory.process_memory_command("Remember my name is Ganza"))
    
    print("\nTesting command: 'Remember I am trying to read books'")
    print(memory.process_memory_command("Remember I am trying to read books"))
    
    print("\nTesting Retrieval command:")
    print(memory.process_memory_command("What do you remember about me?"))
    
    print("\nLLM Context Prompt Generated:")
    print(memory.get_context_for_llm())
    
    print("\nTesting Forget command:")
    print(memory.process_memory_command("Forget I am trying to read books"))
    print(memory.process_memory_command("What do you remember about me?"))
    
    # Clean up test file
    if os.path.exists(MEMORIES_FILE):
        os.remove(MEMORIES_FILE)
