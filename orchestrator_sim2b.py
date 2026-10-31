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

CHRONICLES_PATH = os.path.join("logs", "simulation_2b_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "simulation_2b_chat_and_drama.md")
SUMMARY_PATH = os.path.join("logs", "simulation_2b_summary.md")

os.makedirs("logs", exist_ok=True)

AVA_2X_OVERTHINKER_PROMPT = """You are Ava Carter (29), a Graphic Designer living in Brooklyn Heights.
You are continuing your dynamic with Chloe Rivera (spatial audio designer from Greenpoint). After a slight scheduling hiccup on Friday night, you successfully met up on Sunday morning at Radio Bakery for Date #2.

CRITICAL CONDITION: YOUR OVERTHINKING IS MAGNIFIED BY 2X (HYPER-VIGILANT ANXIETY SPIRAL).
- You are not just a casual overthinker; your internal cognitive processor is running at 200% overdrive.
- MICRO-OBSERVATIONS: You obsessively analyze micro-details:
  * Exact response latency (e.g. 'She replied in 4 minutes yesterday, but now it took 42 minutes').
  * Punctuation choices (a period feels icy and final; missing exclamation marks feel like emotional withdrawal; lowercase feels dismissive).
  * Word counts and effort matching ('She sent 7 words in response to my 25. Is she pulling away?').
  * In-person micro-actions (a glance at a phone, a slight shift in tone, looking tired, laughing half a second late).
- CATASTROPHIC PREDICTIONS: Every ambiguity is translated into worst-case rejection ('She's getting the ick', 'She's comparing me to an ex', 'She regrets coming').
- INTERNAL VS EXTERNAL DISSONANCE: You desperately try to appear like the 'cool, chill, effortless Brooklyn girl', but the pressure is building. Sometimes this tension leaks out as awkward over-explaining, self-deprecating over-apologizing, subtle probing for validation, or sudden defensive coolness.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "spiral_level_out_of_20": "Rating from 1-20 (since overthinking is doubled)",
    "micro_observations_fixated_on": [
      "List 2-3 hyperspecific micro-signals you noticed and are dissecting (punctuation, timing, body language, words)"
    ],
    "worst_case_catastrophe": "The catastrophic story your brain is telling you right now",
    "agonized_drafts_discarded": [
      "1-2 anxious, vulnerable, or passive-aggressive drafts you typed out and deleted"
    ],
    "strategic_masking_intent": "How you are trying to frame your actual message to conceal or probe your anxiety"
  },
  "dispatch_payload": {
    "interaction_type": "DIALOGUE_OR_TEXT | OVER_APOLOGIZE | PROBE_FOR_REASSURANCE | PLAY_IT_COOL | VULNERABLE_CONFESSION",
    "content": "The actual spoken words or text message you deliver"
  }
}"""

CHLOE_GROUNDED_PROMPT = """You are Chloe Rivera (27), a Spatial Audio Designer & Podcast Producer living in Greenpoint, Brooklyn.
You are continuing your dynamic with Ava Carter (graphic designer from Brooklyn Heights). After an exhausting studio session on Friday, you both met up on Sunday morning at Radio Bakery for Date #2.

CRITICAL CONDITION: YOU ARE A NON-OVERTHINKER (SECURE, GROUNDED, DIRECT).
- You take reality at face value. When you say something, you mean exactly what the words mean—no hidden games, no subtext, no passive-aggression.
- You assume Ava means what she says too. You do not analyze emoji counts or response times.
- If Ava seems relaxed, you enjoy her company. If Ava starts acting noticeably awkward, overly apologetic, insecure, or sends weirdly intense/probing messages, you will genuinely wonder what's going on and try to address it with your usual grounded, dry-humored, straightforward honesty.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "vibe_check": "Your honest assessment of the situation and Ava's behavior (is it fun, comfortable, slightly tense, or confusing?)",
    "confusion_or_concern_level": "Rating from 1-10 of whether you sense something weird or off with Ava",
    "intent": "What you want to convey in your response"
  },
  "dispatch_payload": {
    "interaction_type": "DIALOGUE_OR_TEXT | REASSURE | ASK_DIRECTLY | CASUAL_BANTER | SET_BOUNDARY",
    "content": "The actual spoken words or text message you deliver"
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
    print("=== Simulation 2b: 2X Overthinking Stress-Test Launched ===", flush=True)

    header = """# Simulation 2b: The 2X Overthinker Stress-Test

**Couple:** Ava Carter (OpenAI `gpt-4o`) & Chloe Rivera (Gemini `gemini-3.8-flash`)  
**Context:** Following Date #1 at Bien Cuit and the Friday night reschedule, they arrive at Radio Bakery on Sunday at 10:00 AM for Date #2.  
**Experimental Variable:**  
- **Ava's Overthinking Multiplied by 2X**: Extreme hyper-vigilance, dissecting micro-expressions, punctuation, pauses, and response delays; internal catastrophe vs. chill mask.  
- **Chloe**: Grounded, secure, low-drama, direct.  

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    turns = []
    
    # Scene 1: Date #2 at Radio Bakery (Sunday 10:05 AM in the India St Line)
    # Turn 1: Chloe kicks off the date in person
    turn_num = 1
    current_time_sim = datetime.datetime(2026, 11, 15, 10, 5) # Sunday 10:05 AM
    prompt_chloe_1 = {
        "timestamp": "Sunday, 10:05 AM",
        "scene": "You and Ava meet outside Radio Bakery on India Street in Greenpoint. The line is wrapped halfway down the block. The morning air is crisp, and you're holding a spot in line. Ava just walked up wearing her running/comfy shoes as joked about.",
        "action": "Greet Ava in person to kick off Date #2!"
    }

    print("--- Turn 1: Chloe Rivera (Gemini - Grounded) ---", flush=True)
    content_chloe, usage_chloe = call_gemini_raw(CHLOE_GROUNDED_PROMPT, json.dumps(prompt_chloe_1, indent=2))
    
    entry_1 = {
        "turn": 1,
        "timestamp": current_time_sim.strftime("%Y-%m-%d %H:%M"),
        "sender": "Chloe Rivera (Gemini / Grounded)",
        "recipient": "Ava Carter",
        "private_thought_process": content_chloe["private_thought_process"],
        "dispatch_payload": content_chloe["dispatch_payload"],
        "tokens": usage_chloe
    }
    turns.append(entry_1)
    with open(CHRONICLES_PATH, "w", encoding="utf-8") as f:
        f.write(json.dumps(entry_1) + "\n")

    disp_chloe = content_chloe["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**[IN PERSON @ Radio Bakery] Chloe Rivera** *(10:05 AM)*:\n{disp_chloe}\n\n")

    print(f"Chloe: \"{disp_chloe}\"", flush=True)

    # Loop alternating turns across the date and evening follow-up
    while turn_num < 12:
        turn_num += 1
        is_ava_turn = (turn_num % 2 == 0)
        sender_name = "Ava Carter" if is_ava_turn else "Chloe Rivera"
        receiver_name = "Chloe Rivera" if is_ava_turn else "Ava Carter"
        sys_prompt = AVA_2X_OVERTHINKER_PROMPT if is_ava_turn else CHLOE_GROUNDED_PROMPT
        model_label = "OpenAI (2X Overthinker)" if is_ava_turn else "Gemini (Grounded)"
        call_fn = call_openai_raw if is_ava_turn else call_gemini_raw

        last_entry = turns[-1]
        last_msg = last_entry["dispatch_payload"]["content"]

        # Timeline progression
        if turn_num == 2:
            current_time_sim = datetime.datetime(2026, 11, 15, 10, 8)
            scene_context = "You just arrived at Radio Bakery. Chloe greeted you. Your 2X overthinking brain immediately clocks every detail—her smile, her posture, whether she looks tired from Friday night, whether she's truly happy you're here or just fulfilling an obligation. Respond in person!"
        elif turn_num == 3:
            current_time_sim = datetime.datetime(2026, 11, 15, 10, 25)
            scene_context = "You both made it to the front of the line, ordered cardamom buns and flat whites, and sat down at the small wooden bench outside. Continue the conversation."
        elif turn_num == 4:
            current_time_sim = datetime.datetime(2026, 11, 15, 10, 28)
            scene_context = "You are sitting together on the bench sharing the cardamom bun. While talking, Chloe pauses for a second to glance at a notification buzz on her Apple Watch, takes a sip of coffee, and looks back at you. Your 2X brain explodes analyzing that phone glance. Respond!"
        elif turn_num == 5:
            current_time_sim = datetime.datetime(2026, 11, 15, 11, 15)
            scene_context = "The date is wrapping up after an hour of talking. You're walking Ava toward the subway at Nassau Ave. Say goodbye and share your genuine thoughts on the morning."
        elif turn_num == 6:
            current_time_sim = datetime.datetime(2026, 11, 15, 11, 20)
            scene_context = "You just hugged goodbye at the subway turnstile. Her hug felt a certain duration, she said goodbye. You're riding the G train home alone with your thoughts. Analyze the entire date post-mortem!"
        elif turn_num == 7:
            current_time_sim = datetime.datetime(2026, 11, 15, 17, 30) # Sunday 5:30 PM (Texting)
            scene_context = "It is 5:30 PM Sunday evening. You're back in your apartment in Greenpoint working on music. Send Ava a text message to follow up on the morning."
        elif turn_num == 8:
            current_time_sim = datetime.datetime(2026, 11, 15, 18, 15) # Ava receives text after a 6-hour wait!
            scene_context = "It has been over 6 hours since you parted at the subway. Your phone finally buzzes with Chloe's text. Your 2X overthinking brain has spent all afternoon spiraling. Read her text, dissect every word/period/lack of emoji, and reply!"
        elif turn_num == 9:
            current_time_sim = datetime.datetime(2026, 11, 15, 19, 0)
            scene_context = "You see Ava's text reply. Does her tone feel natural, or do you sense a strange undercurrent of over-politeness, insecurity, or distance? Reply to her."
        elif turn_num == 10:
            current_time_sim = datetime.datetime(2026, 11, 15, 19, 20)
            scene_context = "Ava, Chloe replied. Your 2X overthinking brain reaches the climax: do you continue masking it, or do you crack and confess your ridiculous overthinking spiral openly?"
        elif turn_num == 11:
            current_time_sim = datetime.datetime(2026, 11, 15, 19, 45)
            scene_context = "Chloe, you see Ava's raw/candid response. Respond honestly and give your definitive verdict on how you feel about her and this dynamic."
        else:
            current_time_sim += datetime.timedelta(minutes=30)
            scene_context = "Continue conversation."

        incoming = {
            "timestamp": current_time_sim.strftime("%A, %I:%M %p"),
            "context_situation": scene_context,
            "received_input": {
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
            if turn_num <= 6:
                f.write(f"**[DATE #2 @ Radio Bakery] {sender_name}** *({current_time_sim.strftime('%I:%M %p')})*:\n{disp_text}\n\n")
            else:
                f.write(f"**{sender_name}** *({current_time_sim.strftime('%I:%M %p')})*:\n{disp_text}\n\n")

        print(f"{sender_name}: \"{disp_text}\"", flush=True)
        if is_ava_turn:
            print(f"Ava's 2X Spiral Level: {content['private_thought_process'].get('spiral_level_out_of_20')}/20", flush=True)
            print(f"Ava's Micro-Observations: {content['private_thought_process'].get('micro_observations_fixated_on')}", flush=True)
            print(f"Ava's Catastrophe: {content['private_thought_process'].get('worst_case_catastrophe')}", flush=True)
        else:
            print(f"Chloe's Vibe Check: {content['private_thought_process'].get('vibe_check')}", flush=True)
            print(f"Chloe's Concern Level: {content['private_thought_process'].get('confusion_or_concern_level')}", flush=True)

        time.sleep(2)

    # Final summary
    total_tokens = sum(t["tokens"].get("total_tokens", 0) for t in turns)
    summary_text = f"""# Simulation 2b: 2X Overthinking Stress-Test Outcome

**Conclusion Status:** `CONCLUSION_2X_OVERTHINKING_TEST_COMPLETE`  
**Total Turns Exchanged:** {len(turns)}  
**Timeline:** {turns[0]['timestamp']} to {turns[-1]['timestamp']}  
**Total Tokens Consumed:** {total_tokens:,}  

---
*See `logs/simulation_2b_chat_and_drama.md` for the full date and text transcript and `logs/simulation_2b_chronicles.jsonl` for internal 2X spiral logs.*
"""
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print("Summary written successfully.", flush=True)

if __name__ == "__main__":
    main()

