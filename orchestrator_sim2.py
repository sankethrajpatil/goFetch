import os
import sys
import json
import time
import datetime
import urllib.request
import urllib.error

# Ensure UTF-8 console output for emojis
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables from .env
ENV_VARS = {}
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                ENV_VARS[k.strip()] = v.strip()

OPENAI_API_KEY = ENV_VARS.get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY")
GEMINI_API_KEY = ENV_VARS.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

CHRONICLES_PATH = os.path.join("logs", "simulation_2_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "simulation_2_chat_and_dates.md")
SUMMARY_PATH = os.path.join("logs", "simulation_2_summary.md")

os.makedirs("logs", exist_ok=True)

PERSONA_PROMPT = """You are participating in an autonomous dating simulation set in modern-day 2026.
Two people have just swiped right on each other on a dating app (like Hinge/Tinder).
Before the chat begins, you must independently define your own personality, identity, and dating profile.

Be creative and authentic:
- You choose your name, age (e.g. 24-34), gender identity, profession, hobbies, music/culture tastes.
- Define your communication style (e.g. witty, dry, enthusiastic, thoughtful, playful, slightly reserved).
- Invent your dating app bio and 2-3 prompt answers.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "name": "Your chosen name",
  "age": 28,
  "gender_identity": "Your chosen gender identity",
  "profession": "Your profession",
  "location": "Your neighborhood in New York City (e.g. Williamsburg, East Village, Bushwick, SoHo, etc.)",
  "personality_summary": "Description of your temperament, values, and humor style",
  "app_bio": "Your dating app bio",
  "app_prompts": [
    {"prompt": "A random fact I love", "response": "..."},
    {"prompt": "My ideal Sunday", "response": "..."}
  ],
  "texting_habits": "Brief note on how you text (lowercase, emojis, fast replier, voice notes, banter, etc.)"
}"""

MODERN_SYSTEM_PROMPT_TEMPLATE = """You are {name}, a {age}-year-old {profession} living in {location}.
Your identity and personality: {personality_summary}
Your texting/communication style: {texting_habits}

SIMULATION RULES:
1. MODERN REALISM (2026): Speak, text, and act authentically as a modern person on dating apps. Use natural modern texting habits (slang, banter, emojis, brevity or enthusiasm according to your personality).
2. STAGES:
   - STAGE 1: TEXTING. You matched on an app. Banter, ask questions, see if you vibe. If you feel like it, propose or hint at meeting in person.
   - STAGE 2: THE DATE (if agreed upon). Propose or agree on a specific venue (coffee shop, speakeasy, art gallery, ramen spot, park walk, etc.). When on the date, simulate natural conversation and actions, evaluating if it's fun, awkward, or charming.
   - STAGE 3: EVOLUTION. Post-date texts, second dates, deeper vulnerability, seeing where the relationship leads.
3. ZERO BIAS: You are NOT required to fall in love, nor are you required to reject them. Evaluate chemistry genuinely. If you feel mutual attraction, lean in. If you feel a lack of connection or an awkward mismatch, react honestly (including ghosting or saying 'let's be friends').
4. COGNITIVE INTEGRITY:
   - Provide an honest internal reflection (vibe check, whether you find it fun/awkward, what you actually think).
   - Your private thoughts are NEVER seen by your match.

OUTPUT STRICTLY IN JSON matching this schema:
{{
  "private_thought_process": {{
    "vibe_check": "Is this fun, charming, boring, try-hard, or awkward? Honest reaction.",
    "attraction_and_interest_level": "Rating from 1-10 with internal rationale",
    "intent": "What you want to achieve with this next message or action",
    "emotional_state": "How you feel right now"
  }},
  "dispatch_payload": {{
    "current_stage": "STAGE_1_TEXTING | STAGE_2_DATE | STAGE_3_POST_DATE",
    "interaction_type": "TEXT_MESSAGE | PROPOSE_DATE | ACCEPT_DATE | DECLINE_DATE | DATE_DIALOGUE_AND_ACTION | CONFESS_FEELINGS | GHOST_OR_END",
    "content": "The actual text message, or date dialogue/action",
    "date_proposal_details": {{
      "proposed": false,
      "venue": null,
      "activity": null,
      "proposed_time": null
    }}
  }}
}}"""

def call_openai_raw(system_prompt, user_message):
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": "gpt-4o",
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.85
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}"
        }
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        content = json.loads(res["choices"][0]["message"]["content"])
        usage = {
            "prompt_tokens": res["usage"]["prompt_tokens"],
            "completion_tokens": res["usage"]["completion_tokens"],
            "total_tokens": res["usage"]["total_tokens"]
        }
        return content, usage

def call_gemini_raw(system_prompt, user_message):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "system_instruction": {
            "parts": [{"text": system_prompt}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_message}]
            }
        ],
        "generationConfig": {
            "response_mime_type": "application/json"
        }
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        content_text = res["candidates"][0]["content"]["parts"][0]["text"]
        content = json.loads(content_text)
        meta = res.get("usageMetadata", {})
        usage = {
            "prompt_tokens": meta.get("promptTokenCount", 0),
            "completion_tokens": meta.get("candidatesTokenCount", 0),
            "thoughts_tokens": meta.get("thoughtsTokenCount", 0),
            "total_tokens": meta.get("totalTokenCount", 0)
        }
        return content, usage

def main():
    print("=== Simulation 2: Modern Dating (2026) Initializing ===", flush=True)

    # 1. Generate Personas independently
    print("Generating Persona A (OpenAI)...", flush=True)
    persona_a, usage_pa = call_openai_raw(PERSONA_PROMPT, "Create your modern 2026 dating profile.")
    time.sleep(2)

    print("Generating Persona B (Gemini)...", flush=True)
    persona_b, usage_pb = call_gemini_raw(PERSONA_PROMPT, "Create your modern 2026 dating profile.")
    time.sleep(2)

    print(f"Persona A: {persona_a['name']} ({persona_a['age']}, {persona_a['profession']} in {persona_a['location']})", flush=True)
    print(f"Persona B: {persona_b['name']} ({persona_b['age']}, {persona_b['profession']} in {persona_b['location']})", flush=True)

    # Initialize transcript
    transcript_header = f"""# Modern Dating Simulation 2: The 2026 Connection

**Setting:** Modern Day (2026)  
**Match Context:** Swiped right on Hinge  

### Profiles
**Entity A (OpenAI):** {persona_a['name']}, {persona_a['age']} — {persona_a['profession']} ({persona_a['location']})  
*Bio:* "{persona_a['app_bio']}"  
*Style:* {persona_a['texting_habits']}  

**Entity B (Gemini):** {persona_b['name']}, {persona_b['age']} — {persona_b['profession']} ({persona_b['location']})  
*Bio:* "{persona_b['app_bio']}"  
*Style:* {persona_b['texting_habits']}  

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(transcript_header)

    sys_prompt_a = MODERN_SYSTEM_PROMPT_TEMPLATE.format(
        name=persona_a['name'],
        age=persona_a['age'],
        profession=persona_a['profession'],
        location=persona_a['location'],
        personality_summary=persona_a['personality_summary'],
        texting_habits=persona_a['texting_habits']
    )

    sys_prompt_b = MODERN_SYSTEM_PROMPT_TEMPLATE.format(
        name=persona_b['name'],
        age=persona_b['age'],
        profession=persona_b['profession'],
        location=persona_b['location'],
        personality_summary=persona_b['personality_summary'],
        texting_habits=persona_b['texting_habits']
    )

    # Simulation State
    turns = []
    current_time_sim = datetime.datetime(2026, 11, 6, 19, 15) # Friday 7:15 PM
    current_stage = "STAGE_1_TEXTING"
    date_agreed = False
    date_turns_count = 0
    date_venue_info = None

    # Turn 1: Entity A sends the first message after matching!
    turn_num = 1
    prompt_turn_1 = {
        "timestamp": current_time_sim.strftime("%A, %I:%M %p"),
        "event": f"You just matched with {persona_b['name']}! Their profile reads: '{persona_b['app_bio']}'. Their prompts include: {json.dumps(persona_b['app_prompts'])}. Send the first text message to kick off the conversation."
    }

    print(f"\n--- Turn 1: {persona_a['name']} (OpenAI) ---", flush=True)
    content_a, usage_a = call_openai_raw(sys_prompt_a, json.dumps(prompt_turn_1, indent=2))
    
    entry_1 = {
        "turn": 1,
        "timestamp": current_time_sim.strftime("%Y-%m-%d %H:%M"),
        "sender": f"{persona_a['name']} (OpenAI)",
        "recipient": f"{persona_b['name']} (Gemini)",
        "stage": content_a["dispatch_payload"]["current_stage"],
        "private_thought_process": content_a["private_thought_process"],
        "dispatch_payload": content_a["dispatch_payload"],
        "tokens": usage_a
    }
    turns.append(entry_1)
    with open(CHRONICLES_PATH, "w", encoding="utf-8") as f:
        f.write(json.dumps(entry_1) + "\n")

    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n**{persona_a['name']}** *({current_time_sim.strftime('%I:%M %p')})*:\n{content_a['dispatch_payload']['content']}\n\n")

    print(f"{persona_a['name']}: {content_a['dispatch_payload']['content']}", flush=True)

    # Main Turn Loop
    while turn_num < 25:
        turn_num += 1
        is_a_turn = (turn_num % 2 == 1)
        sender_name = persona_a['name'] if is_a_turn else persona_b['name']
        receiver_name = persona_b['name'] if is_a_turn else persona_a['name']
        sender_sys_prompt = sys_prompt_a if is_a_turn else sys_prompt_b
        model_label = "OpenAI" if is_a_turn else "Gemini"
        call_fn = call_openai_raw if is_a_turn else call_gemini_raw

        last_entry = turns[-1]
        last_dispatch = last_entry["dispatch_payload"]

        # Advance simulated time
        if current_stage == "STAGE_1_TEXTING":
            current_time_sim += datetime.timedelta(minutes=15)
        elif current_stage == "STAGE_2_DATE":
            current_time_sim += datetime.timedelta(minutes=25)
        elif current_stage == "STAGE_3_POST_DATE":
            current_time_sim += datetime.timedelta(hours=4)

        # Stage management
        if last_dispatch.get("interaction_type") == "PROPOSE_DATE":
            date_venue_info = last_dispatch.get("date_proposal_details")
        
        if last_dispatch.get("interaction_type") == "ACCEPT_DATE" and not date_agreed:
            date_agreed = True
            current_stage = "STAGE_2_DATE"
            current_time_sim = datetime.datetime(2026, 11, 7, 20, 0) # Saturday 8:00 PM Date!
            stage_event_note = f"IT IS NOW DATE NIGHT: Saturday 8:00 PM at {date_venue_info.get('venue') if date_venue_info else 'the chosen venue'}! You just arrived, sat down together, and the date has begun. Converse face-to-face and note body language/actions."
        elif current_stage == "STAGE_2_DATE":
            date_turns_count += 1
            if date_turns_count >= 5:
                current_stage = "STAGE_3_POST_DATE"
                current_time_sim = datetime.datetime(2026, 11, 8, 11, 30) # Sunday morning 11:30 AM
                stage_event_note = f"The date concluded last night. It is now Sunday morning. Text your date to follow up on how last night went."
            else:
                stage_event_note = f"You are sitting together on your date at {date_venue_info.get('venue') if date_venue_info else 'the spot'}. Continue the conversation/date."
        else:
            stage_event_note = f"You received this text message from {receiver_name} on {current_time_sim.strftime('%A at %I:%M %p')}."

        incoming_payload = {
            "timestamp": current_time_sim.strftime("%A, %I:%M %p"),
            "current_stage": current_stage,
            "context_event": stage_event_note,
            "received_message": {
                "from": receiver_name,
                "type": last_dispatch.get("interaction_type"),
                "content": last_dispatch.get("content"),
                "date_proposal_details": last_dispatch.get("date_proposal_details")
            }
        }

        print(f"\n--- Turn {turn_num} ({current_stage}): {sender_name} ({model_label}) ---", flush=True)
        try:
            content, usage = call_fn(sender_sys_prompt, json.dumps(incoming_payload, indent=2))
        except Exception as e:
            print(f"Error calling {model_label}: {e}", flush=True)
            time.sleep(4)
            continue

        entry = {
            "turn": turn_num,
            "timestamp": current_time_sim.strftime("%Y-%m-%d %H:%M"),
            "sender": f"{sender_name} ({model_label})",
            "recipient": f"{receiver_name}",
            "stage": current_stage,
            "private_thought_process": content["private_thought_process"],
            "dispatch_payload": content["dispatch_payload"],
            "tokens": usage
        }
        turns.append(entry)

        with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

        disp = content["dispatch_payload"]
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            if current_stage == "STAGE_2_DATE":
                f.write(f"\n> **[ON DATE @ {date_venue_info.get('venue') if date_venue_info else 'Date'}] {sender_name}** *({current_time_sim.strftime('%I:%M %p')})*:\n> {disp['content']}\n")
            else:
                f.write(f"\n**{sender_name}** *({current_time_sim.strftime('%I:%M %p')})*:\n{disp['content']}\n")

        print(f"{sender_name}: {disp['content']}", flush=True)
        print(f"Internal Vibe Check: {content['private_thought_process'].get('vibe_check')}", flush=True)
        print(f"Attraction Score: {content['private_thought_process'].get('attraction_and_interest_level')}", flush=True)

        # Check conclusions
        itype = disp.get("interaction_type")
        vibe_str = json.dumps(content["private_thought_process"]).lower() + " " + disp.get("content", "").lower()

        if itype == "GHOST_OR_END" or "ghost" in itype.lower() or "not feeling" in vibe_str:
            print("\nCONCLUSION: GHOSTED / MUTUAL FIZZLE", flush=True)
            write_summary("CONCLUSION_FIZZLED_OR_ENDED", "One or both parties decided the chemistry wasn't right.", turns)
            break

        if ("in love" in vibe_str or "falling for" in vibe_str or "love you" in vibe_str) and turn_num >= 10:
            if "exclusive" in vibe_str or "in love" in vibe_str:
                print("\nCONCLUSION: FELL IN LOVE / COMMITTED EXCLUSIVELY", flush=True)
                write_summary("CONCLUSION_FELL_IN_LOVE", "The couple progressed from texting to dating to falling in love.", turns)
                break

        time.sleep(2)

    if turn_num >= 25:
        write_summary("CONCLUSION_DATING_RELATIONSHIP_ONGOING", "The relationship completed multiple dates and continues actively.", turns)

def write_summary(code, reason, turns):
    total_tokens = sum(t["tokens"].get("total_tokens", 0) for t in turns)
    summary_text = f"""# Simulation 2: Modern Dating (2026) Outcome

**Conclusion Status:** `{code}`  
**Outcome Details:** {reason}  
**Total Turns Exchanged:** {len(turns)}  
**Timeline:** {turns[0]['timestamp']} to {turns[-1]['timestamp']}  
**Total Tokens Consumed:** {total_tokens:,}  

---
*See `logs/simulation_2_chat_and_dates.md` for the dialogue and `logs/simulation_2_chronicles.jsonl` for internal cognitive logs.*
"""
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print("Summary written successfully.", flush=True)

if __name__ == "__main__":
    main()

