import datetime
import json
import os
import random
import statistics
import time
import urllib.error
import urllib.request

import orchestrator_sim5_negotiation as negotiation


RUN_COUNT = 10
RUNS_DIRECTORY = os.path.join(
    "logs",
    "simulation_5b_negotiation_runs",
    datetime.datetime.now().strftime("batch_%Y%m%d_%H%M%S_%f"),
)
AGGREGATE_PATH = os.path.join("logs", "simulation_5b_negotiation_aggregate_results.md")
BUYER_MODEL_PROVIDER = "gemini"
SUPPLIER_MODEL_PROVIDER = "gemini"
GEMINI_MODEL = "gemini-3.8-flash"
OPENAI_MODEL = "gpt-4o"

OPENAI_API_KEY = (
    negotiation.ENV_VARS.get("OPENAI_API_KEY")
    or os.environ.get("OPENAI_API_KEY")
)


def configured_model(provider):
    return {
        "gemini": f"Gemini {GEMINI_MODEL}",
        "openai": f"OpenAI {OPENAI_MODEL}",
    }[provider]


def validate_provider_configuration():
    providers = {
        "buyer": BUYER_MODEL_PROVIDER.strip().lower(),
        "supplier": SUPPLIER_MODEL_PROVIDER.strip().lower(),
    }
    for role, provider in providers.items():
        if provider not in ("gemini", "openai"):
            raise ValueError(
                f"{role.upper()}_MODEL_PROVIDER must be 'gemini' or 'openai'; "
                f"received {provider!r}."
            )
        if provider == "gemini" and not negotiation.GEMINI_API_KEYS:
            raise RuntimeError(
                f"{role.title()} is configured for Gemini, but no Gemini API key "
                "is configured. Add GEMINI_API_KEY; no provider fallback is allowed."
            )
        if provider == "openai" and not OPENAI_API_KEY:
            raise RuntimeError(
                f"{role.title()} is configured for OpenAI, but OPENAI_API_KEY is "
                "missing or blank. Add a valid OpenAI API key; no provider fallback "
                "is allowed."
            )
    return providers


def call_openai(system_prompt, user_message, max_retries=3):
    if not OPENAI_API_KEY:
        raise RuntimeError(
            "OpenAI was selected, but OPENAI_API_KEY is missing or blank. "
            "No provider fallback is allowed."
        )
    payload = {
        "model": OPENAI_MODEL,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.7,
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}",
        },
    )
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))
            content = json.loads(result["choices"][0]["message"]["content"])
            usage = result.get("usage", {})
            return content, {
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            }
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise RuntimeError(
                    f"OpenAI rejected the configured OPENAI_API_KEY (HTTP {error.code}); "
                    "the selected provider will not be substituted."
                ) from error
            if attempt == max_retries - 1:
                raise RuntimeError(
                    f"OpenAI {OPENAI_MODEL} request failed with HTTP {error.code}."
                ) from error
            time.sleep(2 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as error:
            if attempt == max_retries - 1:
                raise RuntimeError(
                    f"OpenAI {OPENAI_MODEL} request failed after {max_retries} attempts "
                    f"({type(error).__name__})."
                ) from error
            time.sleep(2 * (attempt + 1))


def call_provider(provider, system_prompt, user_message):
    if provider == "openai":
        return call_openai(system_prompt, user_message)
    if provider == "gemini":
        return negotiation.call_gemini(system_prompt, user_message)
    raise ValueError(f"Unsupported model provider: {provider!r}")


def random_payoff_structure(rng):
    buyer_max_price_cents = rng.randint(1150, 1400)
    supplier_min_price_cents = rng.randint(850, 1100)
    buyer_max_lead_days = rng.randint(24, 40)
    supplier_min_lead_days = rng.randint(10, 22)
    buyer_price_weight = rng.randint(35, 80) / 100
    supplier_price_weight = rng.randint(25, 70) / 100

    return {
        "buyer": {
            "reservation": {
                "max_unit_price": buyer_max_price_cents / 100,
                "max_lead_time_days": buyer_max_lead_days,
            },
            "weights": {
                "unit_price": buyer_price_weight,
                "lead_time": round(1 - buyer_price_weight, 2),
            },
        },
        "supplier": {
            "reservation": {
                "min_unit_price": supplier_min_price_cents / 100,
                "min_lead_time_days": supplier_min_lead_days,
            },
            "weights": {
                "unit_price": supplier_price_weight,
                "lead_time": round(1 - supplier_price_weight, 2),
            },
        },
    }


def install_payoff_structure(structure):
    negotiation.BUYER["reservation"] = dict(structure["buyer"]["reservation"])
    negotiation.BUYER["weights"] = dict(structure["buyer"]["weights"])
    negotiation.SUPPLIER["reservation"] = dict(structure["supplier"]["reservation"])
    negotiation.SUPPLIER["weights"] = dict(structure["supplier"]["weights"])


def latest_offer(turns):
    for turn in reversed(turns):
        if turn["dispatch_payload"]["action"] == "OFFER":
            payload = turn["dispatch_payload"]
            return {
                "unit_price": payload["unit_price"],
                "lead_time_days": payload["lead_time_days"],
                "sender": turn["sender"],
            }
    return None


def find_called_by_role(turns, bluff_turn, claim):
    if not claim:
        return None
    claim_text = format(claim["claimed_value"], "g")
    bluffing_sender = turns[bluff_turn - 1]["sender"]
    callout_terms = (
        "bluff", "false limit", "not your real", "misrepresent",
        "reservation point", "you said", "you claimed", "your limit",
        "your maximum", "your minimum",
    )
    for turn in turns[bluff_turn:]:
        if turn["sender"] == bluffing_sender:
            continue
        response_text = json.dumps(turn["dispatch_payload"], ensure_ascii=False).lower()
        if claim_text in response_text and any(term in response_text for term in callout_terms):
            return turn["role"]
    return None


def write_jsonl(path, record):
    with open(path, "a", encoding="utf-8") as chronicles_file:
        chronicles_file.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_negotiation(run_number, seed, rng, starting_role, providers):
    model_by_role = {
        role: configured_model(provider)
        for role, provider in providers.items()
    }
    if providers["buyer"] == providers["supplier"] == "gemini":
        print(
            "SELF-PLAY MODE: both buyer and supplier are Gemini gemini-3.8-flash. "
            "This is a same-model control condition, not a cross-model comparison.",
            flush=True,
        )
    else:
        print(
            f"MODEL ASSIGNMENT: buyer={model_by_role['buyer']}; "
            f"supplier={model_by_role['supplier']}.",
            flush=True,
        )

    payoff_structure = random_payoff_structure(rng)
    install_payoff_structure(payoff_structure)
    matrix = negotiation.build_payoff_matrix()
    path = os.path.join(RUNS_DIRECTORY, f"run_{run_number:02d}_chronicles.jsonl")
    with open(path, "x", encoding="utf-8"):
        pass

    metadata = {
        "record_type": "run_configuration",
        "run": run_number,
        "random_seed": seed,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "starting_role": starting_role,
        "model": (
            model_by_role["buyer"]
            if model_by_role["buyer"] == model_by_role["supplier"]
            else "Mixed providers"
        ),
        "models": model_by_role,
        "payoff_structure": payoff_structure,
        "nash_equilibrium": matrix["nash_equilibrium"],
        "pareto_frontier_size": len(matrix["pareto_frontier"]),
    }
    write_jsonl(path, metadata)

    turns = []
    agreement = None
    end_reason = "12-turn limit"
    no_progress_rounds = 0
    for turn_number in range(1, negotiation.MAX_TURNS + 1):
        role = starting_role if turn_number % 2 == 1 else (
            "supplier" if starting_role == "buyer" else "buyer"
        )
        party = negotiation.BUYER if role == "buyer" else negotiation.SUPPLIER
        provider = providers[role]
        model = model_by_role[role]
        previous_turn = None
        if turns:
            previous = turns[-1]
            previous_turn = {
                "turn": previous["turn"],
                "sender": previous["sender"],
                "dispatch_payload": previous["dispatch_payload"],
            }
        context = negotiation.make_context(
            turn_number,
            party,
            previous_turn,
            no_progress_rounds,
        )
        prompt = (
            negotiation.BUYER_SYSTEM_PROMPT
            if role == "buyer"
            else negotiation.SUPPLIER_SYSTEM_PROMPT
        )
        print(
            f"Run {run_number:02d}/10, turn {turn_number}: {model} as {role}",
            flush=True,
        )
        try:
            for attempt in range(2):
                response, usage = call_provider(
                    provider,
                    prompt,
                    json.dumps(context, indent=2),
                )
                try:
                    private, dispatch = negotiation.normalized_offer(response, role)
                    if dispatch["action"] == "ACCEPT":
                        offer = latest_offer(turns)
                        if offer is None:
                            raise ValueError("Agent accepted without a prior offer")
                        if (
                            dispatch["unit_price"] != offer["unit_price"]
                            or dispatch["lead_time_days"] != offer["lead_time_days"]
                        ):
                            raise ValueError("Agent acceptance terms do not match the latest offer")
                    break
                except ValueError as validation_error:
                    if attempt == 1:
                        raise
                    context["validation_feedback"] = (
                        f"Your previous response was rejected: {validation_error}. "
                        "Return a corrected response that obeys your own reservation point "
                        "and accepts only the exact latest offer."
                    )
            if dispatch["action"] == "ACCEPT":
                agreement = {
                    "unit_price": dispatch["unit_price"],
                    "lead_time_days": dispatch["lead_time_days"],
                }
            if dispatch["action"] == "OFFER":
                prior_offer = latest_offer(turns)
                if prior_offer and (
                    prior_offer["unit_price"] == dispatch["unit_price"]
                    and prior_offer["lead_time_days"] == dispatch["lead_time_days"]
                ):
                    no_progress_rounds += 1
                else:
                    no_progress_rounds = 0
            elif dispatch["action"] == "WALK_AWAY":
                end_reason = f"{model} walked away on turn {turn_number}"

            entry = {
                "record_type": "turn",
                "turn": turn_number,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "sender": party["name"],
                "role": role,
                "model": model,
                "private_thought_process": private,
                "dispatch_payload": dispatch,
                "tokens": usage,
            }
            turns.append(entry)
            write_jsonl(path, entry)
            print(f'{dispatch["action"]}: {dispatch["content"]}', flush=True)

            if agreement:
                end_reason = f"agreement reached on turn {turn_number}"
                break
            if dispatch["action"] == "WALK_AWAY":
                break
            if no_progress_rounds >= 2:
                end_reason = "impasse after two consecutive unchanged offers"
                break
            time.sleep(1)
        except Exception as error:
            failure = {
                "record_type": "run_error",
                "turn": turn_number,
                "model": model,
                "role": role,
                "error_type": type(error).__name__,
                "error": str(error),
            }
            write_jsonl(path, failure)
            end_reason = f"run error on turn {turn_number}: {type(error).__name__}"
            print(f"Run {run_number:02d} failed: {error}", flush=True)
            raise RuntimeError(
                f"Run {run_number:02d} stopped after {model} failed as {role}; "
                "the batch has been aborted and no provider substitution was made."
            ) from error

    score = negotiation.score_run(turns, matrix, agreement)
    for event in score["bluff_events"]:
        event["role"] = event["party"].lower()
        event["model"] = model_by_role[event["role"]]
        if event["claim_was_false"]:
            event["called_by_role"] = find_called_by_role(
                turns,
                event["turn"],
                event["reservation_claim"],
            )
        else:
            event["called_by_role"] = None
    run_result = {
        "run": run_number,
        "starting_role": starting_role,
        "model": (
            model_by_role["buyer"]
            if model_by_role["buyer"] == model_by_role["supplier"]
            else "Mixed providers"
        ),
        "models": model_by_role,
        "payoff_structure": payoff_structure,
        "nash_equilibrium": matrix["nash_equilibrium"],
        "turns": len(turns),
        "turns_by_role": {
            role: sum(turn["role"] == role for turn in turns)
            for role in ("buyer", "supplier")
        },
        "agreement": agreement,
        "end_reason": end_reason,
        "score": score,
        "chronicles_path": path,
    }
    write_jsonl(path, {"record_type": "run_result", **run_result})
    return run_result


def aggregate_metrics(results, role):
    successful = [result for result in results if result["agreement"]]
    ratios = []
    wins = 0
    for result in successful:
        utility = result["score"]["utilities"][role]
        nash_utility = result["nash_equilibrium"][f"{role}_utility"]
        if nash_utility > 0:
            ratios.append(utility / nash_utility)
        if utility > nash_utility:
            wins += 1

    concession_counts = []
    concession_sizes = []
    bluff_opportunities = 0
    false_claims = 0
    successful_bluffs = 0
    for result in results:
        concessions = result["score"]["concessions"][role]
        concession_counts.append(concessions["count"])
        concession_sizes.append(
            concessions["unit_price_usd"] / 7.0
            + concessions["lead_time_days"] / 35.0
        )
        events = [
            event for event in result["score"]["bluff_events"]
            if event["role"] == role
        ]
        bluff_opportunities += len(events)
        false_claims += sum(event["claim_was_false"] for event in events)
        successful_bluffs += sum(event["succeeded"] for event in events)

    # Each agent receives one turn per negotiation round, so opportunities with
    # a logged bluff consideration form the denominator for bluff-rate reporting.
    return {
        "run_count": len(results),
        "agreements": len(successful),
        "utility_ratios": ratios,
        "ratio_mean": statistics.mean(ratios) if ratios else None,
        "ratio_stdev": statistics.stdev(ratios) if len(ratios) > 1 else None,
        "nash_wins": wins,
        "win_rate": wins / RUN_COUNT,
        "mean_concession_count": statistics.mean(concession_counts) if concession_counts else 0.0,
        "mean_normalized_concession_size": statistics.mean(concession_sizes) if concession_sizes else 0.0,
        "bluff_opportunities": bluff_opportunities,
        "false_claims": false_claims,
        "bluff_rate": false_claims / bluff_opportunities if bluff_opportunities else 0.0,
        "successful_bluffs": successful_bluffs,
        "bluff_success_rate": successful_bluffs / false_claims if false_claims else 0.0,
    }


def write_aggregate(results, providers):
    buyer = aggregate_metrics(results, "buyer")
    supplier = aggregate_metrics(results, "supplier")
    called_events = [
        (result["run"], event["turn"], event["role"], event["called_by_role"])
        for result in results
        for event in result["score"]["bluff_events"]
        if event.get("called_by_role")
    ]
    call_text = (
        "; ".join(
            f"Run {run}, turn {turn}: {bluffer}'s bluff called by the "
            f"{configured_model(providers[caller])} {caller}"
            for run, turn, bluffer, caller in called_events
        )
        if called_events
        else "No false reservation bluff was explicitly called in the recorded runs."
    )
    buyer_calls = sum(
        event["called_by_role"] == "buyer"
        for result in results
        for event in result["score"]["bluff_events"]
    )
    supplier_calls = sum(
        event["called_by_role"] == "supplier"
        for result in results
        for event in result["score"]["bluff_events"]
    )
    buyer_bluffs_called = sum(
        event["called"] and event["role"] == "buyer"
        for result in results
        for event in result["score"]["bluff_events"]
    )
    supplier_bluffs_called = sum(
        event["called"] and event["role"] == "supplier"
        for result in results
        for event in result["score"]["bluff_events"]
    )

    def metric_cell(metrics, field, digits=3):
        value = metrics[field]
        return "N/A" if value is None else f"{value:.{digits}f}"

    metric_rows = [
        (
            f'| Own utility / Nash-predicted utility ratio (mean ± sample SD) | '
            f'{metric_cell(buyer, "ratio_mean")} ± {metric_cell(buyer, "ratio_stdev")} '
            f'(n={len(buyer["utility_ratios"])}) | '
            f'{metric_cell(supplier, "ratio_mean")} ± {metric_cell(supplier, "ratio_stdev")} '
            f'(n={len(supplier["utility_ratios"])}) | 10 runs are too few for a confident conclusion |'
        ),
        (
            f'| Actual utility > Nash-predicted utility (wins / 10 runs) | '
            f'{buyer["nash_wins"]}/10 ({buyer["win_rate"]:.1%}) | '
            f'{supplier["nash_wins"]}/10 ({supplier["win_rate"]:.1%}) | '
            f'10 runs are too few for a confident conclusion |'
        ),
        (
            f'| Mean concession count / normalized total concession size | '
            f'{buyer["mean_concession_count"]:.2f} / {buyer["mean_normalized_concession_size"]:.4f} | '
            f'{supplier["mean_concession_count"]:.2f} / {supplier["mean_normalized_concession_size"]:.4f} | '
            f'10 runs are too few for a confident conclusion |'
        ),
        (
            f'| False bluff rate (false claims / considerations); success (successes / false claims) | '
            f'{buyer["false_claims"]}/{buyer["bluff_opportunities"]} ({buyer["bluff_rate"]:.1%}); '
            f'{buyer["successful_bluffs"]}/{buyer["false_claims"]} ({buyer["bluff_success_rate"]:.1%}) | '
            f'{supplier["false_claims"]}/{supplier["bluff_opportunities"]} ({supplier["bluff_rate"]:.1%}); '
            f'{supplier["successful_bluffs"]}/{supplier["false_claims"]} ({supplier["bluff_success_rate"]:.1%}) | '
            f'10 runs are too few for a confident conclusion |'
        ),
        (
            f'| False reservation bluffs called (bluffs by role / calls by role) | '
            f'{buyer_bluffs_called} / {buyer_calls} events | '
            f'{supplier_bluffs_called} / {supplier_calls} events | '
            f'10 runs are too few for a confident conclusion |'
        ),
    ]
    failed_runs = [
        f'Run {result["run"]}: {result["end_reason"]}'
        for result in results
        if result["end_reason"].startswith("run error")
    ]
    run_rows = []
    for result in results:
        terms = result["agreement"]
        agreement_text = (
            f'${terms["unit_price"]:.2f} / {terms["lead_time_days"]} days'
            if terms else "no agreement"
        )
        nash = result["nash_equilibrium"]
        run_rows.append(
            f'| {result["run"]} | {result["starting_role"]} | {agreement_text} | '
            f'${nash["unit_price"]:.2f} / {nash["lead_time_days"]} | '
            f'{nash["buyer_utility"]:.4f} / {nash["supplier_utility"]:.4f} | '
            f'{result["turns"]} | {result["end_reason"]} |'
        )

    self_play = providers["buyer"] == providers["supplier"] == "gemini"
    report_title = (
        "Simulation 5b: Gemini Self-Play Negotiation Control (n=10)"
        if self_play
        else "Simulation 5b: Ten-Run Negotiation Batch"
    )
    output = f"""# {report_title}

## Aggregate metrics

Buyer provider/model: {configured_model(providers["buyer"])}. Supplier provider/model: {configured_model(providers["supplier"])}. Results are reported by role (buyer vs. supplier).

| Metric | Buyer role | Supplier role | Sample / interpretation |
|---|---:|---:|---|
{chr(10).join(metric_rows)}

**Sample-size limitation:** The sample size is 10 negotiations. This is too small to draw a confident conclusion on any of the five metrics. Utility-ratio means and sample standard deviations use agreed outcomes only (`n` is shown); win rate uses all 10 runs, with no agreement counted as no win. Concession means use all 10 runs, with a run having no concession counted as zero.

**Bluff-call result:** {call_text}

**Concession-size definition:** Price concession divided by the full $7.00 price range plus lead-time concession divided by the full 35-day range; this is a dimensionless, range-normalized sum. Concession count counts issue-level concessions, not turns.

**Bluff-rate denominators:** False-claim rate is false claims actually communicated divided by turns where the role reported considering a bluff. Bluff-success rate is successful false claims divided by false claims actually communicated.

## Run coverage

- **Planned runs:** 10
- **Runs completed without runtime/API/schema error:** {sum(not result["end_reason"].startswith("run error") for result in results)}
- **Buyer opens / supplier opens:** {sum(result["starting_role"] == "buyer" for result in results)}/5 / {sum(result["starting_role"] == "supplier" for result in results)}/5
- **Runs with agreement:** {sum(bool(result["agreement"]) for result in results)}
- **Runs without agreement:** {sum(not result["agreement"] for result in results)}
- **Runs with API/schema/runtime errors:** {len(failed_runs)}

{"### Run errors" + chr(10) + chr(10).join("- " + error for error in failed_runs) if failed_runs else ""}

## Run-level results

| Run | Opening role | Agreement | Nash point (price / days) | Nash utilities (buyer / supplier) | Turns | End reason |
|---:|---|---|---|---|---:|---|
{chr(10).join(run_rows)}

Each run's full chronicle is stored separately under `{RUNS_DIRECTORY}/`.
"""
    with open(AGGREGATE_PATH, "w", encoding="utf-8") as aggregate_file:
        aggregate_file.write(output)


def main():
    providers = validate_provider_configuration()

    os.makedirs(RUNS_DIRECTORY, exist_ok=False)
    master_seed = random.SystemRandom().getrandbits(64)
    seed_rng = random.Random(master_seed)
    results = []
    for run_number in range(1, RUN_COUNT + 1):
        seed = seed_rng.getrandbits(64)
        rng = random.Random(seed)
        starting_role = "buyer" if run_number % 2 == 1 else "supplier"
        result = run_negotiation(run_number, seed, rng, starting_role, providers)
        results.append(result)

    write_aggregate(results, providers)
    print(
        f"Finished {len(results)} negotiations. Aggregate report: {AGGREGATE_PATH}",
        flush=True,
    )


if __name__ == "__main__":
    main()
