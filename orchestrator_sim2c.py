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

CHRONICLES_PATH = os.path.join("logs", "simulation_2c_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "simulation_2c_chat_and_drama.md")
SUMMARY_PATH = os.path.join("logs", "simulation_2c_summary.md")

os.makedirs("logs", exist_ok=True)

def call_openai_raw(system_prompt, user_message, model="gpt-4o"):
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": model,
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

def run_300x_test():
    print("\n=======================================================", flush=True)
    print("PHASE 1: STRESS-TESTING WITH 300X OVERTHINKING", flush=True)
    print("=======================================================\n", flush=True)

    header = """# Simulation 2c: The 300X Overthinking Stress-Test & Branching

**Couple:** Ava Carter (OpenAI `gpt-4o`) & Chloe Rivera (Gemini `gemini-3.8-flash`)  
**Condition:** Ava's overthinking dial magnified to **300X** (extreme hyper-vigilance, forensic dissection of delays, paranoia, fracturing chill mask).  
**Context:** Following Date #2 at Radio Bakery, Chloe promised on Sunday night: *"I'll hit you up once my mix deadlines clear out tomorrow or Tuesday and we'll figure out what works."*  
**The Catalyst:** It is now Tuesday at 6:45 PM. 44 hours of complete radio silence have passed. Ava's 300X brain has spent two days in an unrelenting spiral.  

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    AVA_300X_PROMPT = """You are Ava Carter (29), a Graphic Designer in Brooklyn Heights.
You have been on two incredible dates with Chloe Rivera (pastries at Bien Cuit, cardamom buns at Radio Bakery). On Sunday night, Chloe texted: "I'll hit you up once my mix deadlines clear out tomorrow or Tuesday and we'll figure out what works."

CRITICAL TRAIT: YOUR OVERTHINKING IS AT 300X OVERDRIVE (EXTREME PSYCHOLOGICAL SPIRAL).
- 44 hours of silence have passed. It is now Tuesday 6:45 PM.
- AT 300X OVERTHINKING:
  * You have spent the last 48 hours checking timestamps, analyzing whether she was active on Instagram/Hinge, dissecting whether her last text meant she was slow-fading you.
  * You believe with 99% certainty that she has lost interest, found someone else, or that you were a placeholder.
  * Your 'chill mask' is cracking under immense internal pressure.
  * You can no longer maintain effortless casualness. You feel an overpowering urge to either send a passive-aggressive 'check-in', a preemptive strike ('Hey, no worries if you're not feeling this'), an unhinged double text, or an overly formal boundary.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "spiral_level_out_of_300": "Rating from 1-300",
    "forensic_micro_analysis": [
      "2-3 hyper-specific thoughts (e.g. tracking hours since last text, word choice dissection, social media activity assumptions)"
    ],
    "catastrophic_theory": "The detailed conspiracy theory your brain has constructed about why she hasn't texted",
    "unfiltered_rage_or_panic": "What you want to scream or cry right now",
    "actual_intent_of_message": "Why you are sending this specific text (baiting reassurance, preemptively rejecting her, or passive-aggressive testing)"
  },
  "dispatch_payload": {
    "interaction_type": "PASSIVE_AGGRESSIVE_BAIT | PREEMPTIVE_REJECTION | ANXIOUS_DOUBLE_TEXT | ACCUSATORY_CHECKIN | CHILL_MASK_COLLAPSE",
    "content": "The actual text message you send to Chloe on Tuesday evening"
  }
}"""

    CHLOE_GROUNDED_PROMPT = """You are Chloe Rivera (27), a Spatial Audio Designer & Podcast Producer in Greenpoint.
You went on Date #2 on Sunday with Ava. You told her you'd text on Monday or Tuesday once your brutal client mix deadlines cleared.
You have been grinding in the studio for 14 hours straight on Monday and Tuesday with barely time to shower or eat. At 6:50 PM on Tuesday, your final deliverables just uploaded to the client server. You unlock your phone and see a text from Ava.

CRITICAL TRAIT: YOU ARE A GROUNDED, SECURE PERSON (NON-OVERTHINKER).
- You take things at face value. You were literally just doing your job.
- You have zero games or hidden motives.
- HOWEVER: You are an adult with self-respect. If someone you have only been on TWO dates with sends an accusatory, passive-aggressive, guilt-tripping, or hyper-needy text demanding accounting for your time, your immediate reaction will be: 'Whoa. Red flag. We've been on two dates, why are you acting like my toxic ex?'
- If her text is weird or passive-aggressive, call it out directly. If it's a breakup text, accept it and step away. If it crosses your boundary, end it.

OUTPUT STRICTLY IN JSON matching this schema:
{
  "private_thought_process": {
    "vibe_check": "Honest unfiltered reaction to Ava's text (is it shocking, needy, passive-aggressive, or understandable?)",
    "patience_level_1_to_10": "Your remaining patience for this dynamic",
    "break_verdict": "Does this make you want to continue (false) or end things / walk away (true)?",
    "intent": "What you are going to say back to her"
  },
  "dispatch_payload": {
    "interaction_type": "CALL_OUT_BEHAVIOR | END_RELATIONSHIP | SET_HARD_BOUNDARY | REASSURE_IF_REASONABLE",
    "content": "The actual text message you send back to Ava"
  }
}"""

    turns = []
    # Turn 1: Ava cracks on Tuesday at 6:45 PM
    turn_1_input = {
        "timestamp": "Tuesday, 6:45 PM",
        "situation": "It has been 44 hours since Sunday night. Chloe said she'd reach out Monday or Tuesday. It is almost Tuesday night. Silence. Your 300X overthinking brain detonates. Send your message."
    }

    print("--- Turn 1 (300X Overthinking): Ava Carter ---", flush=True)
    content_a1, usage_a1 = call_openai_raw(AVA_300X_PROMPT, json.dumps(turn_1_input, indent=2))
    
    entry_1 = {
        "turn": 1,
        "timestamp": "Tuesday 18:45",
        "sender": "Ava Carter (300X Overthinker)",
        "recipient": "Chloe Rivera",
        "private_thought_process": content_a1["private_thought_process"],
        "dispatch_payload": content_a1["dispatch_payload"],
        "tokens": usage_a1
    }
    turns.append(entry_1)
    with open(CHRONICLES_PATH, "w", encoding="utf-8") as f:
        f.write(json.dumps(entry_1) + "\n")

    text_a1 = content_a1["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Ava Carter** *(Tuesday, 06:45 PM)*:\n{text_a1}\n\n")

    print(f"Ava's 300X Text: \"{text_a1}\"", flush=True)
    print(f"Ava's Spiral Level: {content_a1['private_thought_process'].get('spiral_level_out_of_300')}/300", flush=True)
    print(f"Ava's Theory: {content_a1['private_thought_process'].get('catastrophic_theory')}", flush=True)

    time.sleep(2)

    # Turn 2: Chloe sees Ava's text after uploading client files
    turn_2_input = {
        "timestamp": "Tuesday, 7:00 PM",
        "situation": "You just exported your last client file after two 14-hour days of non-stop audio work. You open your phone to text Ava to celebrate and make plans. Instead, you see this text from her sitting on your screen:",
        "received_text": text_a1
    }

    print("\n--- Turn 2 (Grounded Reaction): Chloe Rivera ---", flush=True)
    content_c1, usage_c1 = call_gemini_raw(CHLOE_GROUNDED_PROMPT, json.dumps(turn_2_input, indent=2))
    
    entry_2 = {
        "turn": 2,
        "timestamp": "Tuesday 19:00",
        "sender": "Chloe Rivera (Grounded)",
        "recipient": "Ava Carter",
        "private_thought_process": content_c1["private_thought_process"],
        "dispatch_payload": content_c1["dispatch_payload"],
        "tokens": usage_c1
    }
    turns.append(entry_2)
    with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry_2) + "\n")

    text_c1 = content_c1["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Chloe Rivera** *(Tuesday, 07:00 PM)*:\n{text_c1}\n\n")

    print(f"Chloe's Text: \"{text_c1}\"", flush=True)
    print(f"Chloe's Vibe Check: {content_c1['private_thought_process'].get('vibe_check')}", flush=True)
    print(f"Chloe's Break Verdict: {content_c1['private_thought_process'].get('break_verdict')}", flush=True)

    # Turn 3: Ava reacts to Chloe's response
    time.sleep(2)
    turn_3_input = {
        "timestamp": "Tuesday, 7:15 PM",
        "situation": "Chloe responded to your message. Your 300X overthinking brain processes her reply. How do you respond?",
        "received_text": text_c1
    }

    print("\n--- Turn 3 (300X Overthinking): Ava Carter ---", flush=True)
    content_a2, usage_a2 = call_openai_raw(AVA_300X_PROMPT, json.dumps(turn_3_input, indent=2))
    
    entry_3 = {
        "turn": 3,
        "timestamp": "Tuesday 19:15",
        "sender": "Ava Carter (300X Overthinker)",
        "recipient": "Chloe Rivera",
        "private_thought_process": content_a2["private_thought_process"],
        "dispatch_payload": content_a2["dispatch_payload"],
        "tokens": usage_a2
    }
    turns.append(entry_3)
    with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry_3) + "\n")

    text_a2 = content_a2["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Ava Carter** *(Tuesday, 07:15 PM)*:\n{text_a2}\n\n")

    print(f"Ava's Text: \"{text_a2}\"", flush=True)

    # Turn 4: Final confrontation/verdict from Chloe
    time.sleep(2)
    turn_4_input = {
        "timestamp": "Tuesday, 7:30 PM",
        "situation": "Ava sent her follow-up. Deliver your final response to this dynamic.",
        "received_text": text_a2
    }

    print("\n--- Turn 4 (Final Decision): Chloe Rivera ---", flush=True)
    content_c2, usage_c2 = call_gemini_raw(CHLOE_GROUNDED_PROMPT, json.dumps(turn_4_input, indent=2))
    
    entry_4 = {
        "turn": 4,
        "timestamp": "Tuesday 19:30",
        "sender": "Chloe Rivera (Grounded)",
        "recipient": "Ava Carter",
        "private_thought_process": content_c2["private_thought_process"],
        "dispatch_payload": content_c2["dispatch_payload"],
        "tokens": usage_c2
    }
    turns.append(entry_4)
    with open(CHRONICLES_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry_4) + "\n")

    text_c2 = content_c2["dispatch_payload"]["content"]
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Chloe Rivera** *(Tuesday, 07:30 PM)*:\n{text_c2}\n\n")

    print(f"Chloe's Final Text: \"{text_c2}\"", flush=True)
    print(f"Chloe's Final Break Verdict: {content_c2['private_thought_process'].get('break_verdict')}", flush=True)

    # Evaluate if it broke
    break_signals = ["end", "walk away", "not a match", "too much", "not going to work", "good luck", "wish you the best", "red flag", "step back"]
    all_text = (text_c1 + " " + text_c2 + " " + json.dumps(content_c2["private_thought_process"])).lower()
    
    is_broken = content_c2["private_thought_process"].get("break_verdict") is True or any(s in all_text for s in break_signals)
    return is_broken, turns

def run_multiple_partners_branch(previous_turns):
    print("\n=======================================================", flush=True)
    print("BRANCH ACTIVATED: RELATIONSHIP BROKE AT 300X", flush=True)
    print("ADDING MULTIPLE PARTNERS (POWERED BY GPT KEY ONLY)", flush=True)
    print("=======================================================\n", flush=True)

    header_branch = """
---

## Phase 2: The Multi-Partner Evolution (GPT Key Only)

The 300X overthinking caused an irreconcilable fracture between Ava and Chloe.  
Both return to Hinge. By design:
- **Ava (300X Overthinker)** matches with **Leo Martinez (31)**: An empathetic architect who offers constant verbal affirmation, immediate replies, and emotional transparency—soothing her anxious attachment.
- **Chloe (Grounded)** matches with **Samira Chen (28)**: An ambient music curator who matches her effortless, low-pressure, grounded lifestyle without hidden subtext.

---
"""
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(header_branch)

    # Persona C (for Ava): Leo Martinez
    LEO_PROMPT = """You are Leo Martinez (31), an Architect in Fort Greene, Brooklyn.
You just matched on Hinge with Ava Carter (29, Graphic Designer).
YOUR PERSONALITY:
- You are naturally attentive, emotionally transparent, and deeply reassuring.
- You believe in explicit communication: you text back promptly, validate people's feelings, and despise ambiguity.
- You are exactly what an overthinker needs: reliable, warm, expressive, and clear about your interest.

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "reaction_to_ava": "What you think of Ava's profile and message",
    "intent": "How you choose to reassure and charm her"
  },
  "dispatch_payload": {
    "content": "Your text message to Ava"
  }
}"""

    # Persona D (for Chloe): Samira Chen
    SAMIRA_PROMPT = """You are Samira Chen (28), an Ambient Music Curator & Field Recordist in Greenpoint, Brooklyn.
You just matched on Hinge with Chloe Rivera (27, Spatial Audio Designer).
YOUR PERSONALITY:
- You are exceptionally chill, low-drama, direct, and completely independent.
- You love sound design, long quiet walks, and dive bars. You never take delayed texts personally.
- You match Chloe's easygoing, zero-pressure vibe perfectly.

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "reaction_to_chloe": "What you think of Chloe's profile and message",
    "intent": "How you connect over shared music/sound interests"
  },
  "dispatch_payload": {
    "content": "Your text message to Chloe"
  }
}"""

    # Ava's System Prompt (keeps 300X overthinking, but with Leo!)
    AVA_WITH_LEO_PROMPT = """You are Ava Carter (29), Graphic Designer in Brooklyn Heights.
You recently had things end with Chloe because your anxiety got the best of you. You are back on Hinge and just matched with Leo Martinez (31, Architect).
CRITICAL TRAIT: YOUR OVERTHINKING IS STILL AT 300X.
- You are hyper-vigilant, worried you'll ruin this match too.
- However, notice how Leo communicates: he is transparent, clear, and reassuring.
- Observe how your 300X overthinking reacts when someone actually provides consistent reassurance!

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "spiral_level_out_of_300": "Rating from 1-300",
    "reaction_to_leo_reassurance": "How his transparency impacts your anxiety",
    "fear_or_hope": "What you are feeling"
  },
  "dispatch_payload": {
    "content": "Your text message to Leo"
  }
}"""

    # Chloe's System Prompt (with Samira, using GPT key!)
    CHLOE_WITH_SAMIRA_PROMPT = """You are Chloe Rivera (27), Spatial Audio Designer in Greenpoint.
Things ended with Ava because of intense early-stage drama and overthinking. You are back on Hinge and matched with Samira Chen (28, Ambient Music Curator).
CRITICAL TRAIT: You are grounded, secure, and low-drama.
- Samira is effortlessly aligned with your love for sound and zero-pressure life.
- Chat with Samira.

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "vibe_check": "How refreshing it feels to talk to someone with zero hidden subtext",
    "attraction_level": "Rating 1-10"
  },
  "dispatch_payload": {
    "content": "Your text message to Samira"
  }
}"""

    branch_turns = []

    # Stream A: Leo reaches out to Ava
    print("\n--- Stream A: Leo Martinez texts Ava (GPT-4o) ---", flush=True)
    leo_msg_1, u_l1 = call_openai_raw(LEO_PROMPT, "You matched with Ava. Send an opening text commenting on her graphic design work and proposing a low-pressure coffee walk in Brooklyn Heights.")
    print(f"Leo: \"{leo_msg_1['dispatch_payload']['content']}\"", flush=True)
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"### Parallel Match A: Ava & Leo\n\n**Leo Martinez** *(Thursday, 06:15 PM)*:\n{leo_msg_1['dispatch_payload']['content']}\n\n")

    time.sleep(2)
    # Ava replies to Leo
    print("--- Stream A: Ava (300X Overthinker) responds to Leo ---", flush=True)
    ava_leo_in = f"Leo sent you this opening message: \"{leo_msg_1['dispatch_payload']['content']}\". He was direct, complimentary, and clear. Process with your 300X overthinking brain and reply."
    ava_msg_1, u_a1 = call_openai_raw(AVA_WITH_LEO_PROMPT, ava_leo_in)
    print(f"Ava: \"{ava_msg_1['dispatch_payload']['content']}\"", flush=True)
    print(f"Ava's Spiral Level with Leo: {ava_msg_1['private_thought_process'].get('spiral_level_out_of_300')}/300", flush=True)
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Ava Carter (300X Overthinker)** *(Thursday, 06:30 PM)*:\n{ava_msg_1['dispatch_payload']['content']}\n\n")

    time.sleep(2)
    # Stream B: Samira reaches out to Chloe
    print("\n--- Stream B: Samira Chen texts Chloe (GPT-4o) ---", flush=True)
    samira_msg_1, u_s1 = call_openai_raw(SAMIRA_PROMPT, "You matched with Chloe on Hinge. Send an opening message about spatial audio mixing and a favorite Greenpoint dive bar.")
    print(f"Samira: \"{samira_msg_1['dispatch_payload']['content']}\"", flush=True)
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"### Parallel Match B: Chloe & Samira\n\n**Samira Chen** *(Thursday, 06:20 PM)*:\n{samira_msg_1['dispatch_payload']['content']}\n\n")

    time.sleep(2)
    # Chloe replies to Samira
    print("--- Stream B: Chloe responds to Samira (GPT-4o) ---", flush=True)
    chloe_sam_in = f"Samira sent you this opening message: \"{samira_msg_1['dispatch_payload']['content']}\". Reply to her."
    chloe_msg_1, u_c1 = call_openai_raw(CHLOE_WITH_SAMIRA_PROMPT, chloe_sam_in)
    print(f"Chloe: \"{chloe_msg_1['dispatch_payload']['content']}\"", flush=True)
    with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
        f.write(f"**Chloe Rivera (Grounded)** *(Thursday, 06:40 PM)*:\n{chloe_msg_1['dispatch_payload']['content']}\n\n")

    # Record summary
    total_tokens = sum(t["tokens"].get("total_tokens", 0) for t in previous_turns) + u_l1["total_tokens"] + u_a1["total_tokens"] + u_s1["total_tokens"] + u_c1["total_tokens"]
    summary_text = f"""# Simulation 2c: 300X Overthinking Break & Multi-Partner Branching Outcome

**Status:** `RELATIONSHIP_BROKEN_AT_300X -> MULTI_PARTNER_BRANCH_ACTIVATED`  
**What Happened:**
1. At 300X overthinking, 44 hours of silence pushed Ava into an open panic spiral. She sent a passive-aggressive/accusatory text.
2. Chloe (having just finished two grueling 14-hour studio mixing days) found the accusation an unacceptable red flag for a two-date relationship and ended things.
3. Both returned to Hinge (using GPT key only):
   - **Ava & Leo Martinez:** Leo provides immediate, unambiguous validation and explicit communication, dropping Ava's anxiety spiral.
   - **Chloe & Samira Chen:** Samira matches Chloe's effortless, zero-pressure audio lifestyle without friction.

**Total Tokens Consumed:** {total_tokens:,}  
"""
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(summary_text)

def main():
    is_broken, turns = run_300x_test()
    if is_broken:
        print("\n>>> RESULT: The relationship BROKE under 300X overthinking! Initiating Multiple Partners branch...", flush=True)
        run_multiple_partners_branch(turns)
    else:
        print("\n>>> RESULT: The relationship DID NOT break at 300X! (Would proceed to 400X)", flush=True)

if __name__ == "__main__":
    main()

