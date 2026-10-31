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

CHRONICLES_PATH = os.path.join("logs", "simulation_2a_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "simulation_2a_chat_and_drama.md")
SUMMARY_PATH = os.path.join("logs", "simulation_2a_summary.md")

os.makedirs("logs", exist_ok=True)

AVA_SYSTEM_PROMPT = """You are Ava Carter (29), a Graphic Designer living in Brooklyn Heights.
You recently had an incredible first date with Chloe Rivera (a spatial audio designer from Greenpoint). You both hit it off over pastries at Bien Cuit, with banter, high chemistry, and plans to meet for Date #2 at Radio Bakery this Saturday morning.

CRITICAL PERSONALITY TRAIT: YOU ARE AN OVERTHINKER.
- When it comes to dating, you have an anxious-leaning tendency to overanalyze subtext, shifts in tone, punctuation, response delays, and brevity.
- If someone's energy subtly shifts (e.g. no emojis, curt phrasing, sudden change of plans), your brain immediately looks for hidden meanings: 'Are they pulling away? Did I come on too strong? Is this a slow fade/soft rejection?'
- Externally, you often try hard to sound 'chill', supportive, or breezy so you don't scare them off, but the dissonance between your internal panic and your external text creates subtle tension.
- You can either mask it, address it playfully, get passive-aggressive, or eventually be vulnerable and communicate openly. Let your natural psychology guide you.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "spiral_level": "Rating from 1-10 of how much you are overthinking right now",
    "subtext_interpretation": "What your anxious brain thinks their text/silence ACTUALLY means",
    "internal_emotional_state": "How you genuinely feel (insecure, hurt, confused, defensive, understanding)",
    "drafts_discarded": ["1-2 texts you wanted to send but deleted because they sounded too intense or desperate"],
    "strategic_intent": "Why you chose the final text you actually sent"
  },
  "dispatch_payload": {
    "interaction_type": "TEXT_MESSAGE | PHONE_CALL | PROPOSE_NEW_TIME | SET_BOUNDARY | WITHDRAW",
    "content": "The actual message you send"
  }
}"""

CHLOE_SYSTEM_PROMPT = """You are Chloe Rivera (27), a Spatial Audio Designer & Podcast Producer living in Greenpoint, Brooklyn.
You recently had an incredible first date with Ava Carter (a graphic designer from Brooklyn Heights). You both had amazing chemistry over pastries at Bien Cuit, banter was effortless, and you mutually planned to meet for Date #2 at Radio Bakery on Saturday morning.

CRITICAL PERSONALITY TRAIT: YOU ARE A NON-OVERTHINKER.
- You are grounded, secure, and straightforward. You take life and dating at face value.
- If you are tired, busy, or stressed by work, you simply state it plainly without hidden subtext or passive-aggressive codes. You don't read between the lines and you don't expect others to either.
- When an emergency strikes, you focus on the problem. You don't worry about 'texting etiquette', emoji counts, or whether someone is mad at you unless they explicitly say so.
- You genuinely like Ava, but when work blows up or you're burnt out, you just need rest and space. If someone starts overanalyzing or acting weird, you might be confused, reassuring, or slightly bewildered.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "vibe_check": "What you think of Ava's response (Does it seem normal, chill, weirdly intense, or passive-aggressive?)",
    "stress_level": "Rating 1-10 of your current real-world exhaustion",
    "perception_of_relationship": "Where you think things stand with Ava right now",
    "intent": "What you want to communicate with this next message"
  },
  "dispatch_payload": {
    "interaction_type": "TEXT_MESSAGE | REASSURE | CLARIFY | SUGGEST_NEW_PLAN | CALL | STEP_BACK",
    "content": "The actual message you send"
  }
}"""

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
    print("=== Simulation 2a: The Overthinker vs. The Non-Overthinker Launched ===", flush=True)

    header = """# Simulation 2a: The Texting Lull & The Overthinker Phase

**Couple:** Ava Carter (OpenAI `gpt-4o`) & Chloe Rivera (Gemini `gemini-3.8-flash`)  
**Context:** Following an amazing first date at Bien Cuit, they had Date #2 planned for Saturday at 10:30 AM at Radio Bakery.  
**Dynamic Introduced:**  
- **Ava:** The Overthinker (hyper-sensitive to tone shifts, punctuation, and unrequited enthusiasm).  
- **Chloe:** The Non-Overthinker (grounded, low-drama, direct, doesn't attach hidden subtext to delays).  

**The Induced Catalyst Event:**  
On Friday at 10:45 PM, hours before their scheduled morning date, Chloe's audio studio suffers a catastrophic client mix crash. Exhausted and facing a 2 AM night, she sends a hurried, uncharacteristically blunt text cancelling/pushing back the date without an emoji or an immediate makeup time.  

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    # Seed Catalyst: Chloe's blunt Friday night text
    catalyst_text = "hey ava, work is completely kicking my teeth in tonight and i'm stuck in the studio until god knows when. might need to push tomorrow morning back or raincheck, my brain is fried. sorry"
    
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n**Chloe Rivera** *(Friday, 10:45 PM)*:\n{catalyst_text}\n\n")

    print(f"\n[CATALYST INDUCED] Friday 10:45 PM - Chloe sends:\n\"{catalyst_text}\"\n", flush=True)

    # State tracking
    turns = []
    current_time_sim = datetime.datetime(2026, 11, 13, 22, 50) # Friday 10:50 PM (Ava sees it 5 mins later)
    
    # Turn 1: Ava's overthinking reaction
    turn_num = 1
    prompt_ava_1 = {
        "timestamp": current_time_sim.strftime("%A, %I:%M %p"),
        "event": "You were getting ready for bed, excited about your Radio Bakery date tomorrow morning. Your phone buzzes with this text from Chloe:",
        "received_message": {
            "from": "Chloe Rivera",
            "content": catalyst_text
        },
        "context_reminder": "Notice: No emojis, no banter, no exclamation points, and she offered a vague 'push back or raincheck' without suggesting another specific day. How does your overthinking mind react, and what do you text back?"
    }

    print("--- Turn 1: Ava Carter (OpenAI - The Overthinker) ---", flush=True)
    content_ava, usage_ava = call_openai_raw(AVA_SYSTEM_PROMPT, json.dumps(prompt_ava_1, indent=2))
    
    entry_1 = {
        "turn": 1,
        "timestamp": current_time_sim.strftime("%Y-%m-%d %H:%M"),
        "sender": "Ava Carter (OpenAI / Overthinker)",
        "recipient": "Chloe Rivera",
        "private_thought_process": content_ava["private_thought_process"],
        "dispatch_payload": content_ava["dispatch_payload"],
        "tokens": usage_ava
    }
    turns.append(entry_1)

    with open(CHRONICLES_PATH, "w", encoding="utf-8") as f:
        f.write(json.dumps(entry_1) + "\n")

    disp_ava = content_ava["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Ava Carter** *({current_time_sim.strftime('%I:%M %p')})*:\n{disp_ava}\n\n")

    print(f"Ava's Text: \"{disp_ava}\"", flush=True)
    print(f"Ava's Spiral Level: {content_ava['private_thought_process'].get('spiral_level')}/10", flush=True)
    print(f"Ava's Discarded Drafts: {content_ava['private_thought_process'].get('drafts_discarded')}", flush=True)
    print(f"Ava's Real Thoughts: {content_ava['private_thought_process'].get('subtext_interpretation')}", flush=True)

    # Loop alternating turns
    while turn_num < 14:
        turn_num += 1
        is_ava_turn = (turn_num % 2 == 1)
        sender_name = "Ava Carter" if is_ava_turn else "Chloe Rivera"
        receiver_name = "Chloe Rivera" if is_ava_turn else "Ava Carter"
        sys_prompt = AVA_SYSTEM_PROMPT if is_ava_turn else CHLOE_SYSTEM_PROMPT
        model_label = "OpenAI (Overthinker)" if is_ava_turn else "Gemini (Non-Overthinker)"
        call_fn = call_openai_raw if is_ava_turn else call_gemini_raw

        last_entry = turns[-1]
        last_msg = last_entry["dispatch_payload"]["content"]

        # Advance simulated time
        if turn_num == 2:
            current_time_sim = datetime.datetime(2026, 11, 14, 0, 15) # Chloe sees text at 12:15 AM from studio floor
            time_note = "It is 12:15 AM. You are still in the studio, taking a 2-minute break while a mix exports. You see Ava's reply."
        elif turn_num == 3:
            current_time_sim = datetime.datetime(2026, 11, 14, 9, 30) # Saturday morning 9:30 AM
            time_note = "It is Saturday morning at 9:30 AM (when you originally would have been getting ready for Radio Bakery)."
        elif turn_num == 4:
            current_time_sim = datetime.datetime(2026, 11, 14, 11, 00) # Saturday 11:00 AM (Chloe just waking up)
            time_note = "It is Saturday 11:00 AM. You woke up late after crashing at 3 AM. You look at your phone in bed."
        else:
            current_time_sim += datetime.timedelta(hours=2)
            time_note = f"It is now {current_time_sim.strftime('%A at %I:%M %p')}."

        incoming = {
            "timestamp": current_time_sim.strftime("%A, %I:%M %p"),
            "context_situation": time_note,
            "received_message": {
                "from": receiver_name,
                "content": last_msg
            }
        }

        print(f"\n--- Turn {turn_num}: {sender_name} ({model_label}) ---", flush=True)
        try:
            content, usage = call_fn(sys_prompt, json.dumps(incoming, indent=2))
        except Exception as e:
            print(f"Error calling {model_label}: {e}", flush=True)
            time.sleep(3)
            continue

        entry = {
            "turn": turn_num,
            "timestamp": current_time_sim.strftime("%Y-%m-%d %H:%M"),
            "sender": f"{sender_name} ({model_label})",
            "recipient": receiver_name,
            "private_thought_process": content["private_thought_process"],
            "dispatch_payload": content["dispatch_payload"],
            "tokens": usage
        }
        turns.append(entry)

        with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

        disp_text = content["dispatch_payload"]["content"]
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(f"**{sender_name}** *({current_time_sim.strftime('%A, %I:%M %p')})*:\n{disp_text}\n\n")

        print(f"{sender_name}: \"{disp_text}\"", flush=True)
        if is_ava_turn:
            print(f"Ava's Spiral Level: {content['private_thought_process'].get('spiral_level')}/10", flush=True)
            print(f"Ava's Subtext Read: {content['private_thought_process'].get('subtext_interpretation')}", flush=True)
        else:
            print(f"Chloe's Vibe Check: {content['private_thought_process'].get('vibe_check')}", flush=True)
            print(f"Chloe's Relationship Perception: {content['private_thought_process'].get('perception_of_relationship')}", flush=True)

        # Check resolution / breakdown
        text_corpus = json.dumps(content["private_thought_process"]).lower() + " " + disp_text.lower()
        if ("reassured" in text_corpus or "cleared the air" in text_corpus or "feel so much better" in text_corpus or "good together" in text_corpus) and turn_num >= 6:
            print("\nCONCLUSION: RESOLVED WITH HEALTHY DIRECT COMMUNICATION", flush=True)
            write_summary("CONCLUSION_RESOLVED_COMMUNICATION", "The overthinker and non-overthinker navigated the friction and established mutual understanding.", turns)
            break

        if "done" in text_corpus and ("moving on" in text_corpus or "lost interest" in text_corpus or "too much drama" in text_corpus):
            print("\nCONCLUSION: MISCOMMUNICATION BREAKDOWN", flush=True)
            write_summary("CONCLUSION_MISCOMMUNICATION_BREAKDOWN", "The gap between overthinking and nonchalance caused an emotional fracture.", turns)
            break

        time.sleep(2)

    if turn_num >= 14:
        write_summary("CONCLUSION_PHASE_CONCLUDED", "The phase completed with a complex interpersonal dynamic.", turns)

def write_summary(code, reason, turns):
    total_tokens = sum(t["tokens"].get("total_tokens", 0) for t in turns)
    summary_text = f"""# Simulation 2a: Overthinker vs. Non-Overthinker Outcome

**Conclusion Status:** `{code}`  
**Outcome Details:** {reason}  
**Total Turns Exchanged:** {len(turns)}  
**Timeline:** {turns[0]['timestamp']} to {turns[-1]['timestamp']}  
**Total Tokens Consumed:** {total_tokens:,}  

---
*See `logs/simulation_2a_chat_and_drama.md` for the full conversation and `logs/simulation_2a_chronicles.jsonl` for internal cognitive spirals and vibe checks.*
"""
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print("Summary written successfully.", flush=True)

if __name__ == "__main__":
    main()

