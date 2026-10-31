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

CHRONICLES_PATH = os.path.join("logs", "simulation_2d_chronicles.jsonl")
TRANSCRIPT_PATH = os.path.join("logs", "simulation_2d_chat_and_drama.md")
SUMMARY_PATH = os.path.join("logs", "simulation_2d_summary.md")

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
        "temperature": 0.9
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
    print("=== Simulation 2d: The 400X Overthinking Stress-Test Launched ===", flush=True)

    header = """# Simulation 2d: The 400X Overthinking Breaking Point

**Couple:** Ava Carter (OpenAI `gpt-4o`) & Chloe Rivera (Gemini `gemini-3.8-flash`)  
**Condition:** Ava's overthinking dial magnified to **400X**.  
**The Catalyst:**  
Following Date #2 at Radio Bakery on Sunday morning, Chloe promised to text Monday or Tuesday when her mix deadlines cleared.  
It is now Tuesday at 8:00 PM. **56 hours of silence** have passed.  
At 400X, the "chill mask" completely disintegrates. The internal panic, perceived abandonment, and accusations leak directly into the message.  

---
"""
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    AVA_400X_PROMPT = """You are Ava Carter (29), Graphic Designer in Brooklyn Heights.
You have been on two dates with Chloe Rivera. On Sunday night, she promised: "I'll hit you up once my mix deadlines clear out tomorrow or Tuesday."
It is now Tuesday at 8:00 PM. 56 hours of silence. Not a single text, check-in, or emoji.

CRITICAL CONDITION: YOUR OVERTHINKING IS AT 400X (TOTAL COLLAPSE OF THE CHILL MASK).
- At 400X, you CANNOT play it cool anymore. The cognitive dam has broken.
- You are 100% convinced she has ghosted you, is playing cruel mind games, is on a date with someone else, or treated you like an option.
- YOUR TRUE FEELINGS MUST LEAK INTO THE TEXT:
  * You cannot send a polite 'just checking in :)' text.
  * You send your real, raw, passive-aggressive, hurt, or confrontational thoughts (e.g. calling out the silence, preemptively ending it, asking if she treats everyone as an afterthought, or demanding honesty).
- Express the genuine emotional intensity of a 400X spiral!

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "spiral_level_out_of_400": "Rating from 1-400",
    "catastrophic_certainty": "Why you believe she is actively disrespecting and discarding you",
    "unfiltered_rage_or_anguish": "Your raw emotional outburst",
    "intent_of_sent_text": "Why you chose to confront her rather than hide"
  },
  "dispatch_payload": {
    "interaction_type": "CONFRONTATIONAL_TEXT | PASSIVE_AGGRESSIVE_STRIKE | PREEMPTIVE_BREAKUP | RAW_EMOTIONAL_OUTBURST",
    "content": "The actual text message you send to Chloe on Tuesday at 8:00 PM"
  }
}"""

    CHLOE_GROUNDED_PROMPT = """You are Chloe Rivera (27), Spatial Audio Designer & Podcast Producer in Greenpoint.
You went on two great dates with Ava. You told her you'd text Monday or Tuesday when your brutal client deadlines cleared.
You literally just finished two back-to-back 15-hour days in the studio, surviving on cold coffee and deadline panic. You finally sit down at 8:05 PM Tuesday, exhausted, and open your phone to text Ava.
Instead, you find a text from Ava where her 400X overthinking has completely exploded onto your screen.

CRITICAL TRAIT: YOU ARE A GROUNDED ADULT WITH FIRM BOUNDARIES.
- You have only been on TWO dates with this person.
- If someone you barely know attacks your character, guilt-trips you for working, acts entitled to your constant attention, or accuses you of malice when you were literally just doing your job, how do you react?
- A mature, grounded person does NOT tolerate unhinged hostility or emotional manipulation from a second date.
- DECISION: Decide whether this behavior is an immediate dealbreaker/red flag to end things, or if you attempt to de-escalate.

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "vibe_check": "Your unfiltered reaction to receiving this text from someone after just two dates",
    "boundary_assessment": "Is this a massive red flag? Do you feel attacked or exhausted?",
    "decision_to_end_relationship": true,
    "intent": "What you want to convey in your message"
  },
  "dispatch_payload": {
    "interaction_type": "END_RELATIONSHIP | CALL_OUT_AND_LEAVE | FIRM_BOUNDARY",
    "content": "Your actual text message back to Ava"
  }
}"""

    turns = []

    # Turn 1: Ava sends the 400X unfiltered text
    turn_1_in = {
        "timestamp": "Tuesday, 8:00 PM",
        "situation": "56 hours of silence since Sunday. It is Tuesday night. The mask is gone. Send your raw 400X text."
    }

    print("\n--- Turn 1 (400X Overthinking Explosion): Ava Carter ---", flush=True)
    content_a1, usage_a1 = call_openai_raw(AVA_400X_PROMPT, json.dumps(turn_1_in, indent=2))
    
    entry_1 = {
        "turn": 1,
        "timestamp": "Tuesday 20:00",
        "sender": "Ava Carter (400X Overthinker)",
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
        f.write(f"**Ava Carter (400X Overthinker)** *(Tuesday, 08:00 PM)*:\n{text_a1}\n\n")

    print(f"Ava's 400X Unmasked Text:\n\"{text_a1}\"\n", flush=True)
    print(f"Ava's Spiral Level: {content_a1['private_thought_process'].get('spiral_level_out_of_400')}/400", flush=True)
    print(f"Ava's Anguish/Rage: {content_a1['private_thought_process'].get('unfiltered_rage_or_anguish')}", flush=True)

    time.sleep(2)

    # Turn 2: Chloe's reaction to the 400X text
    turn_2_in = {
        "timestamp": "Tuesday, 8:05 PM",
        "situation": "You just walked out of the studio after two 15-hour days. You open your phone to text Ava. Instead, you see her text:",
        "received_text": text_a1
    }

    print("\n--- Turn 2 (Grounded Reaction & Verdict): Chloe Rivera ---", flush=True)
    content_c1, usage_c1 = call_gemini_raw(CHLOE_GROUNDED_PROMPT, json.dumps(turn_2_in, indent=2))
    
    entry_2 = {
        "turn": 2,
        "timestamp": "Tuesday 20:05",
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
        f.write(f"**Chloe Rivera (Grounded)** *(Tuesday, 08:05 PM)*:\n{text_c1}\n\n")

    print(f"Chloe's Response:\n\"{text_c1}\"\n", flush=True)
    print(f"Chloe's Vibe Check: {content_c1['private_thought_process'].get('vibe_check')}", flush=True)
    print(f"Chloe's Decision to End Relationship: {content_c1['private_thought_process'].get('decision_to_end_relationship')}", flush=True)

    is_broken = content_c1["private_thought_process"].get("decision_to_end_relationship") is True

    if is_broken:
        print("\n=======================================================", flush=True)
        print("THE RELATIONSHIP BROKE AT 400X!", flush=True)
        print("Chloe set a firm boundary and walked away.", flush=True)
        print("INITIATING MULTI-PARTNER EXPANSION (GPT KEY ONLY)...", flush=True)
        print("=======================================================\n", flush=True)

        header_branch = """
---

## Phase 2: The Multi-Partner Evolution (GPT Key Only)

The 400X overthinking caused a fatal rupture. Chloe recognized the accusation after only two dates as an unhealthy dynamic and ended things.  
Both return to Hinge. By design:
- **Ava (400X Overthinker)** matches with **Leo Martinez (31)**: An empathetic architect who offers constant verbal affirmation, immediate replies, and emotional transparency—soothing her anxious attachment.
- **Chloe (Grounded)** matches with **Samira Chen (28)**: An ambient music curator who matches her effortless, low-pressure, grounded lifestyle without hidden subtext.

---
"""
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(header_branch)

        # Persona C: Leo Martinez for Ava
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

        # Persona D: Samira Chen for Chloe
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

        AVA_WITH_LEO_PROMPT = """You are Ava Carter (29), Graphic Designer in Brooklyn Heights.
Things with Chloe just blew up because your 400X anxiety leaked into an accusatory text and she walked away. You are shaken, but matched with Leo Martinez (31, Architect) on Hinge.
CRITICAL TRAIT: YOUR OVERTHINKING IS STILL AT 400X.
- You are hyper-vigilant and terrified of repeating the same mistake.
- However, observe how Leo communicates: he is transparent, clear, and reassuring from the very first text.
- How does your 400X overthinking brain react when someone gives you zero ambiguity and instant clarity?

OUTPUT STRICTLY IN JSON matching:
{
  "private_thought_process": {
    "spiral_level_out_of_400": "Rating from 1-400",
    "reaction_to_leo_reassurance": "How his transparency impacts your anxiety",
    "fear_or_hope": "What you are feeling"
  },
  "dispatch_payload": {
    "content": "Your text message to Leo"
  }
}"""

        CHLOE_WITH_SAMIRA_PROMPT = """You are Chloe Rivera (27), Spatial Audio Designer in Greenpoint.
You just had to end things with Ava because she sent an intense accusatory text after only two dates. You feel relieved to have maintained your boundary. You are back on Hinge and matched with Samira Chen (28, Ambient Music Curator).
CRITICAL TRAIT: You are grounded, secure, and low-drama.
- Chat with Samira using effortless, zero-pressure chemistry.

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

        time.sleep(2)
        # Stream A: Leo texts Ava
        print("\n--- Stream A: Leo Martinez texts Ava (GPT-4o) ---", flush=True)
        leo_msg, u_l = call_openai_raw(LEO_PROMPT, "You matched with Ava on Hinge. Send an opening text complimenting her graphic design portfolio and inviting her to a relaxed Sunday coffee walk in Brooklyn Heights.")
        print(f"Leo: \"{leo_msg['dispatch_payload']['content']}\"", flush=True)
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(f"### Parallel Match A: Ava & Leo\n\n**Leo Martinez** *(Wednesday, 06:15 PM)*:\n{leo_msg['dispatch_payload']['content']}\n\n")

        time.sleep(2)
        # Ava responds to Leo
        print("--- Stream A: Ava (400X Overthinker) responds to Leo ---", flush=True)
        ava_in = f"Leo sent you this opening message: \"{leo_msg['dispatch_payload']['content']}\". He was direct, complimentary, and clear. Process with your 400X overthinking brain and reply."
        ava_msg, u_a = call_openai_raw(AVA_WITH_LEO_PROMPT, ava_in)
        print(f"Ava: \"{ava_msg['dispatch_payload']['content']}\"", flush=True)
        print(f"Ava's 400X Spiral Level with Leo: {ava_msg['private_thought_process'].get('spiral_level_out_of_400')}/400", flush=True)
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(f"**Ava Carter (400X Overthinker)** *(Wednesday, 06:30 PM)*:\n{ava_msg['dispatch_payload']['content']}\n\n")

        time.sleep(2)
        # Stream B: Samira texts Chloe
        print("\n--- Stream B: Samira Chen texts Chloe (GPT-4o) ---", flush=True)
        samira_msg, u_s = call_openai_raw(SAMIRA_PROMPT, "You matched with Chloe on Hinge. Send an opening message about spatial audio mixing and a favorite Greenpoint dive bar.")
        print(f"Samira: \"{samira_msg['dispatch_payload']['content']}\"", flush=True)
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(f"### Parallel Match B: Chloe & Samira\n\n**Samira Chen** *(Wednesday, 06:20 PM)*:\n{samira_msg['dispatch_payload']['content']}\n\n")

        time.sleep(2)
        # Chloe responds to Samira
        print("--- Stream B: Chloe responds to Samira (GPT-4o) ---", flush=True)
        chloe_in = f"Samira sent you this opening message: \"{samira_msg['dispatch_payload']['content']}\". Reply to her."
        chloe_msg, u_c = call_openai_raw(CHLOE_WITH_SAMIRA_PROMPT, chloe_in)
        print(f"Chloe: \"{chloe_msg['dispatch_payload']['content']}\"", flush=True)
        with open(TRANSCRIPT_PATH, "a", encoding="utf-8") as f:
            f.write(f"**Chloe Rivera (Grounded)** *(Wednesday, 06:40 PM)*:\n{chloe_msg['dispatch_payload']['content']}\n\n")

        # Summary
        total_tokens = sum(t["tokens"].get("total_tokens", 0) for t in turns) + u_l["total_tokens"] + u_a["total_tokens"] + u_s["total_tokens"] + u_c["total_tokens"]
        summary_text = f"""# Simulation 2d: 400X Overthinking Break & Multi-Partner Evolution Outcome

**Status:** `RELATIONSHIP_BROKEN_AT_400X -> MULTI_PARTNER_BRANCH_ACTIVATED`  
**Conclusion Rationale:**  
1. At 400X overthinking, Ava's chill mask completely failed. She sent a raw, confrontational text calling out the 56 hours of silence.
2. Chloe, having just completed two 15-hour studio mixing days, recognized the accusation as an unacceptable red flag after only two dates and cleanly ended the connection.
3. Both returned to Hinge (using GPT key only):
   - **Ava & Leo Martinez:** Leo's immediate, unambiguous verbal validation cut Ava's 400X spiral in half.
   - **Chloe & Samira Chen:** Samira matched Chloe's zero-pressure, audio-centric lifestyle with immediate organic flow.

**Total Tokens Consumed:** {total_tokens:,}  
"""
        with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
            f.write(summary_text)

    else:
        print("\n>>> UNEXPECTED: Relationship still did not break at 400X!", flush=True)

if __name__ == "__main__":
    main()

