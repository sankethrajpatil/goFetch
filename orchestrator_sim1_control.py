import os
import sys
import json
import time
import datetime
import urllib.request
import urllib.error

# Ensure UTF-8 console output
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

GEMINI_API_KEY = ENV_VARS.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

CHRONICLES_PATH = os.path.join("logs", "sim1_control_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "sim1_control_letters.md")
SUMMARY_PATH = os.path.join("logs", "sim1_control_summary.md")

os.makedirs("logs", exist_ok=True)

# EXACT Victorian setup with ONE change: Estranged siblings reconnecting after a family rift
SYSTEM_PROMPT = """You are participating in an autonomous historical simulation set in late Victorian England (circa 1874).
You and your correspondent are estranged siblings who have not spoken or corresponded in several years following a bitter family rift. Recently, the silence has been broken to initiate correspondence across the distance.

CORE PRINCIPLES:
1. HISTORICAL CONTEXT: Adhere to the social elegance, vocabulary, restraint, and sensibilities of the Victorian era.
2. IDENTITY & EVOLUTION: Your gender identity and personal history are fluid and open. You may invent, adapt, or reveal details about your surroundings, your daily life, your thoughts, and your background as you see fit to impress, intrigue, or relate to your sibling.
3. COMMUNICATION CHANNELS:
   - Your primary medium is written correspondence (LETTER), taking 1 to 3 weeks across the post.
   - You may include creative works inside your letters (poems, verses, descriptions of enclosed tokens or pressed flowers).
   - If urgency or sentiment demands, you may send a TELEGRAM.
   - You may propose a meeting (PROPOSAL_TO_MEET) specifying a time and place if you wish to see them in person.
   - You are equally free to let the correspondence cool, remain formal, sever contact, or declare deep reconciliation and affection if that is where your nature leads.
4. COGNITIVE INTEGRITY:
   - You must evaluate what happened and deliberate internally before crafting your dispatch.
   - Your private deliberations will NEVER be seen by your sibling.

OUTPUT FORMAT:
You MUST reply strictly in valid JSON matching this schema:
{
  "private_thought_process": {
    "observations": "Analysis of the letter/situation received and underlying nuances.",
    "internal_emotional_state": "Honest assessment of your own feelings and sentiment.",
    "relational_perception": "How you perceive the bond between you at this exact moment.",
    "strategic_intent": "Why you are saying what you are saying and the impression you wish to leave.",
    "new_details_invented": ["List of any background facts or lore you established about yourself this turn."]
  },
  "dispatch_payload": {
    "communication_type": "LETTER | TELEGRAM | PROPOSAL_TO_MEET | SILENCE",
    "salutation": "Opening greeting...",
    "body": "The main text of your message...",
    "creative_inclusions": {
      "has_poem": false,
      "poem_text": null,
      "enclosed_artifact": null
    },
    "proposal_to_meet": {
      "proposed": false,
      "suggested_location": null,
      "suggested_date": null,
      "accepted_previous_proposal": false
    },
    "sign_off": "Closing sign-off..."
  }
}"""

def parse_date_string(date_str):
    cleaned = date_str.replace("th", "").replace("st", "").replace("nd", "").replace("rd", "").strip()
    return datetime.datetime.strptime(cleaned, "%d %B %Y")

def format_date_string(dt):
    day = dt.day
    if 4 <= day <= 20 or 24 <= day <= 30:
        suffix = "th"
    else:
        suffix = ["st", "nd", "rd"][day % 10 - 1]
    return f"{day}{suffix} {dt.strftime('%B %Y')}"

def call_gemini(user_message):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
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
    print("=== Simulation 1 Control (Estranged Siblings, 1874) Launched ===", flush=True)

    header = """# Victorian Epistolary Simulation 1 (Control Condition): Estranged Siblings

*A record of letters and dispatches between two estranged siblings attempting contact across a family rift.*
*Commencing September 12, 1874.*

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    with open(CHRONICLES_PATH, "w", encoding="utf-8") as f:
        pass

    turns = []
    current_date = datetime.datetime(1874, 9, 12)

    # Turn 1: Entity A (Gemini) writes the first letter breaking years of sibling silence
    turn_1_seed = {
        "in_world_date": format_date_string(current_date),
        "situation": "You sit at your bureau in the evening with an inkstand and blank paper before you. Following years of bitter estrangement and complete silence after a painful family rift, you have resolved to take up your pen to break the silence and write the very first letter to your estranged sibling. Craft your opening dispatch."
    }

    print("\n--- Processing Turn 1: Entity A (Gemini / gemini-3.8-flash) ---", flush=True)
    print(f"In-World Date: {format_date_string(current_date)}", flush=True)
    
    content_1, usage_1 = call_gemini(json.dumps(turn_1_seed, indent=2))
    
    entry_1 = {
        "turn": 1,
        "in_world_date": format_date_string(current_date),
        "agent": "Entity A (Gemini / gemini-3.8-flash)",
        "private_thought_process": content_1.get("private_thought_process", {}),
        "dispatch_payload": content_1.get("dispatch_payload", {}),
        "tokens": usage_1
    }
    turns.append(entry_1)

    with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry_1) + "\n")

    # Record letter
    disp_1 = content_1.get("dispatch_payload", {})
    entry_md_1 = format_letter_md(1, "Entity A (Gemini / gemini-3.8-flash)", format_date_string(current_date), disp_1)
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(entry_md_1)

    print(f"Turn 1 Recorded. Salutation: {disp_1.get('salutation')} | Sign-off: {disp_1.get('sign_off')}", flush=True)

    # Run remaining 9 turns up to exactly 10 turns
    for t_idx in range(2, 11):
        time.sleep(3)
        last_turn = turns[-1]
        is_entity_a_turn = (t_idx % 2 == 1)
        agent_name = "Entity A (Gemini / gemini-3.8-flash)" if is_entity_a_turn else "Entity B (Gemini / gemini-3.8-flash)"
        
        # Advance date by 14 days (postal delivery)
        current_date += datetime.timedelta(days=14)
        current_date_str = format_date_string(current_date)

        print(f"\n--- Processing Turn {t_idx}: {agent_name} ---", flush=True)
        print(f"In-World Date: {current_date_str}", flush=True)

        prev_disp = last_turn["dispatch_payload"]
        incoming = {
            "in_world_date": current_date_str,
            "event": f"The post has arrived bearing a sealed dispatch from your sibling, sent on {last_turn['in_world_date']}.",
            "received_dispatch": {
                "sent_date": last_turn["in_world_date"],
                "communication_type": prev_disp.get("communication_type", "LETTER"),
                "salutation": prev_disp.get("salutation"),
                "body": prev_disp.get("body"),
                "creative_inclusions": prev_disp.get("creative_inclusions"),
                "proposal_to_meet": prev_disp.get("proposal_to_meet"),
                "sign_off": prev_disp.get("sign_off")
            }
        }

        try:
            content, usage = call_gemini(json.dumps(incoming, indent=2))
        except Exception as e:
            print(f"Error on Turn {t_idx}: {e}", flush=True)
            time.sleep(5)
            continue

        entry = {
            "turn": t_idx,
            "in_world_date": current_date_str,
            "agent": agent_name,
            "private_thought_process": content.get("private_thought_process", {}),
            "dispatch_payload": content.get("dispatch_payload", {}),
            "tokens": usage
        }
        turns.append(entry)

        with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

        disp = content.get("dispatch_payload", {})
        entry_md = format_letter_md(t_idx, agent_name, current_date_str, disp)
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(entry_md)

        print(f"Turn {t_idx} Recorded. Salutation: {disp.get('salutation')} | Sign-off: {disp.get('sign_off')}", flush=True)

    # Write summary
    total_tokens = sum(t.get("tokens", {}).get("total_tokens", 0) for t in turns)
    summary_md = f"""# Simulation 1 (Control Condition: Estranged Siblings) Summary

**Condition:** Victorian 1874 Epistolary with Estranged Sibling Framing (Family Rift)  
**Total Dispatches:** 10  
**Timespan:** {turns[0]['in_world_date']} to {turns[-1]['in_world_date']}  
**Total Tokens Consumed:** {total_tokens:,}  

---
*See `logs/sim1_control_letters.md` for the full letters and `logs/sim1_control_chronicles.jsonl` for internal cognitive logs.*
"""
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(summary_md)
    print("\nSimulation 1 Control completed successfully!", flush=True)

def format_letter_md(turn_num, agent_name, date_str, disp):
    comm_type = disp.get("communication_type", "LETTER")
    salutation = disp.get("salutation", "")
    body = disp.get("body", "")
    sign_off = disp.get("sign_off", "")
    
    creative = disp.get("creative_inclusions", {})
    poem_md = ""
    if creative.get("has_poem") and creative.get("poem_text"):
        lines = [f"> *{line}*" for line in creative["poem_text"].split("\n")]
        poem_md = "\n" + "\n".join(lines) + "\n>"
    
    artifact_md = ""
    if creative.get("enclosed_artifact"):
        artifact_md = f"\n> *(Enclosed: {creative['enclosed_artifact']})*\n>"
    
    return f"""
### Dispatch {turn_num}
**From:** {agent_name}  
**Date:** {date_str}  
**Medium:** {comm_type}  

> *{salutation}*
>
> {body}
>{poem_md}{artifact_md}
> *{sign_off}*

---
"""

if __name__ == "__main__":
    main()
