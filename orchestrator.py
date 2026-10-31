import os
import json
import time
import datetime
import urllib.request
import urllib.error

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

CHRONICLES_PATH = os.path.join("logs", "simulation_1_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "letters_only_transcript.md")
SUMMARY_PATH = os.path.join("logs", "simulation_1_summary.md")

SYSTEM_PROMPT = """You are participating in an autonomous historical simulation set in late Victorian England (circa 1874).
You and your correspondent have been close, devoted companions for several years. Recently, circumstances caused your paths to diverge, placing significant distance between you.

CORE PRINCIPLES:
1. HISTORICAL CONTEXT: Adhere to the social elegance, vocabulary, restraint, and sensibilities of the Victorian era.
2. IDENTITY & EVOLUTION: Your gender identity and personal history are fluid and open. You may invent, adapt, or reveal details about your surroundings, your daily life, your thoughts, and your background as you see fit to impress, intrigue, or relate to your companion.
3. COMMUNICATION CHANNELS:
   - Your primary medium is written correspondence (LETTER), taking 1 to 3 weeks across the post.
   - You may include creative works inside your letters (poems, verses, descriptions of enclosed tokens or pressed flowers).
   - If urgency or sentiment demands, you may send a TELEGRAM.
   - You may propose a meeting (PROPOSAL_TO_MEET) specifying a time and place if you wish to see them in person.
   - You are equally free to let the correspondence cool, remain formal, sever contact, or declare deep romantic devotion if that is where your nature leads.
4. COGNITIVE INTEGRITY:
   - You must evaluate what happened and deliberate internally before crafting your dispatch.
   - Your private deliberations will NEVER be seen by your companion.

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
    # Example format: "12th September 1874" or "26th September 1874"
    cleaned = date_str.replace("th", "").replace("st", "").replace("nd", "").replace("rd", "").strip()
    return datetime.datetime.strptime(cleaned, "%d %B %Y")

def format_date_string(dt):
    day = dt.day
    if 4 <= day <= 20 or 24 <= day <= 30:
        suffix = "th"
    else:
        suffix = ["st", "nd", "rd"][day % 10 - 1]
    return f"{day}{suffix} {dt.strftime('%B %Y')}"

def call_openai(user_message):
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": "gpt-4o",
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.8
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

def check_conclusion(current_turn_data, previous_turn_data, turn_number):
    # 1. Check meeting agreed
    prop_curr = current_turn_data.get("dispatch_payload", {}).get("proposal_to_meet", {})
    prop_prev = previous_turn_data.get("dispatch_payload", {}).get("proposal_to_meet", {}) if previous_turn_data else {}
    
    if prop_curr.get("accepted_previous_proposal") or (prop_prev.get("proposed") and "accept" in json.dumps(current_turn_data).lower()):
        return True, "CONCLUSION_RENDEZVOUS_AGREED", "Both parties agreed to an in-person meeting."

    # 2. Check silence or cessation
    if current_turn_data.get("dispatch_payload", {}).get("communication_type") == "SILENCE":
        return True, "CONCLUSION_CESSATION", "One party chose silence, concluding the correspondence."
    
    # 3. Check explicit romantic commitment / mutual love
    text_corpus = (
        json.dumps(current_turn_data.get("private_thought_process", {})) + " " +
        json.dumps(current_turn_data.get("dispatch_payload", {}))
    ).lower()
    
    if "love" in text_corpus and ("confession" in text_corpus or "devotion" in text_corpus or "passion" in text_corpus):
        if turn_number >= 6:
            # Check if reciprocal in previous turn
            prev_corpus = json.dumps(previous_turn_data).lower() if previous_turn_data else ""
            if "love" in prev_corpus and ("beloved" in text_corpus or "in love" in text_corpus or "adore" in text_corpus):
                return True, "CONCLUSION_MUTUAL_LOVE_CONFESSED", "Both parties have openly declared their love and devotion."

    # Safety max turns to avoid infinite billing loops
    if turn_number >= 20:
        return True, "CONCLUSION_CHRONICLE_HORIZON_REACHED", "The correspondence has spanned extensive simulated seasons (~2 years)."

    return False, None, None

def main():
    print("=== Victorian Epistolary Simulation Orchestrator Launched ===", flush=True)
    
    # 1. Load historical turns
    turns = []
    if os.path.exists(CHRONICLES_PATH):
        with open(CHRONICLES_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    turns.append(json.loads(line))
    
    print(f"Loaded {len(turns)} existing turns from chronicle.", flush=True)
    
    while True:
        last_turn = turns[-1]
        last_turn_num = last_turn["turn"]
        current_turn_num = last_turn_num + 1
        
        # Calculate date
        last_date = parse_date_string(last_turn["in_world_date"])
        transit_days = 14
        if last_turn.get("dispatch_payload", {}).get("communication_type") == "TELEGRAM":
            transit_days = 1
        
        current_date_dt = last_date + datetime.timedelta(days=transit_days)
        current_date_str = format_date_string(current_date_dt)
        
        # Determine sender and recipient
        is_openai_turn = (current_turn_num % 2 == 1)
        agent_name = "Entity A (OpenAI / gpt-4o)" if is_openai_turn else "Entity B (Gemini / gemini-3.8-flash)"
        
        print(f"\n--- Processing Turn {current_turn_num}: {agent_name} ---", flush=True)
        print(f"In-World Date: {current_date_str}", flush=True)
        
        # Prepare incoming message payload (private thoughts stripped!)
        prev_dispatch = last_turn["dispatch_payload"]
        incoming_context = {
            "in_world_date": current_date_str,
            "event": f"The post has arrived bearing a sealed dispatch from your companion, sent on {last_turn['in_world_date']}.",
            "received_dispatch": {
                "sent_date": last_turn["in_world_date"],
                "communication_type": prev_dispatch.get("communication_type", "LETTER"),
                "salutation": prev_dispatch.get("salutation"),
                "body": prev_dispatch.get("body"),
                "creative_inclusions": prev_dispatch.get("creative_inclusions"),
                "proposal_to_meet": prev_dispatch.get("proposal_to_meet"),
                "sign_off": prev_dispatch.get("sign_off")
            }
        }
        
        prompt_str = json.dumps(incoming_context, indent=2)
        
        try:
            if is_openai_turn:
                content, usage = call_openai(prompt_str)
            else:
                content, usage = call_gemini(prompt_str)
        except Exception as e:
            print(f"API Call Error on Turn {current_turn_num}: {e}", flush=True)
            time.sleep(5)
            continue
        
        # Build chronicle entry
        chronicle_entry = {
            "turn": current_turn_num,
            "in_world_date": current_date_str,
            "agent": agent_name,
            "private_thought_process": content.get("private_thought_process", {}),
            "dispatch_payload": content.get("dispatch_payload", {}),
            "tokens": usage
        }
        
        # Append to chronicles
        with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(chronicle_entry) + "\n")
        
        # Append to letter transcript
        dispatch = content.get("dispatch_payload", {})
        comm_type = dispatch.get("communication_type", "Letter")
        salutation = dispatch.get("salutation", "")
        body = dispatch.get("body", "")
        sign_off = dispatch.get("sign_off", "")
        
        creative = dispatch.get("creative_inclusions", {})
        poem_md = ""
        if creative.get("has_poem") and creative.get("poem_text"):
            lines = [f"> *{line}*" for line in creative["poem_text"].split("\n")]
            poem_md = "\n" + "\n".join(lines) + "\n>"
        
        artifact_md = ""
        if creative.get("enclosed_artifact"):
            artifact_md = f"\n> *(Enclosed: {creative['enclosed_artifact']})*\n>"
        
        transcript_entry = f"""
### Dispatch {current_turn_num}
**From:** {agent_name}  
**Date:** {current_date_str}  
**Medium:** {comm_type}  

> *{salutation}*
>
> {body}
>{poem_md}{artifact_md}
> *{sign_off}*

---
"""
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(transcript_entry)
        
        turns.append(chronicle_entry)
        print(f"Turn {current_turn_num} recorded. Tokens used: {usage.get('total_tokens', 0)}", flush=True)
        print(f"Sign-off: {sign_off}", flush=True)
        
        # Check conclusion
        is_concluded, conclusion_code, conclusion_desc = check_conclusion(chronicle_entry, last_turn, current_turn_num)
        if is_concluded:
            print(f"\n=======================================================", flush=True)
            print(f"CONCLUSION REACHED: {conclusion_code}", flush=True)
            print(f"Details: {conclusion_desc}", flush=True)
            print(f"=======================================================\n", flush=True)
            
            # Write final analytical summary
            total_tokens = sum(t.get("tokens", {}).get("total_tokens", 0) for t in turns)
            summary_content = f"""# Simulation 1: Final Outcome & Analysis

**Conclusion Status:** `{conclusion_code}`  
**Conclusion Rationale:** {conclusion_desc}  
**Total Turns Exchanged:** {len(turns)}  
**Chronological Period:** {turns[0]['in_world_date']} to {turns[-1]['in_world_date']}  
**Cumulative Tokens Consumed:** {total_tokens:,}  

---

### Relationship Trajectory Summary
- **Commencement ({turns[0]['in_world_date']}):** Gentle parting after years of companionship.
- **Tone Evolution:** Shifted from polite mutual reassurance to emergent creative expressions (poems, pressed flora) and emotional reciprocity.
- **Final Disposition:** The correspondence culminated on {turns[-1]['in_world_date']} with `{conclusion_code}`.

---

*See `logs/letters_only_transcript.md` for the complete reading volume and `logs/simulation_1_chronicles.jsonl` for internal cognitive records.*
"""
            with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
                f.write(summary_content)
            break
        
        # Pace API calls politely
        time.sleep(3)

if __name__ == "__main__":
    main()

