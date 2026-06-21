# Methodology — how this repo was built and why it works

> An external reviewer scored this artifact 9.1 / 10 ("Excepcional") in a private hiring challenge. Their notes praised five discipline moves more than any specific feature. This document writes those moves down explicitly so the recipe is reusable on any LLM-over-CRM-data project.

The actual repo lives in `src/`. The baselines and rubric live in `baselines/`. This document is the *connective tissue* — what to do, and in what order, when you build something like this from scratch.

---

## 1. Baseline-then-exceed (before you write any new code)

**The discipline:** before building anything novel, generate the strongest version of "just AI iterating on its own work" — and commit it verbatim to the repo. Your final submission only adds what survives the test "would a fourth AI iteration find this on its own?"

**Why it works:** the alternative is comparing your work to nothing — or to a strawman 1-shot prompt. Both inflate the perceived value of your contribution. A baseline-iterated-by-AI-twice is a *real ceiling*, and the gap between it and your final work is honest delta.

**How it's implemented here:**

- `baselines/v1/` — naïve single-shot AI output. Prompt is committed in `prompt-used.md`, raw output in `raw-output.md`, scoring + Streamlit app in `app.py` + `scoring.py`.
- `baselines/v2/` — fed v1 back into the LLM with one self-critique prompt. No human domain knowledge introduced. Caught 8 substantive issues over v1.
- `baselines/v3/` — same loop, third round. Caught 7 more (mostly UX). Diminishing returns confirmed — stop.
- The submission then has to beat v3, not v0. That's a high bar.

**Reusable pattern:** when starting any "build something on top of an LLM" project, your first day is generating three baselines, not writing your code.

---

## 2. Differentiation rubric (write the contract before you write the code)

**The discipline:** before touching submission code, list the qualitative differentiators that v3 + a fourth iteration would still not produce. Write them down. Each line in the rubric is a feature you commit to building. Features that don't survive "would a fourth iteration find this?" get cut from the rubric *before* you write them.

**Why it works:** the alternative is post-hoc rationalization. You build features, then you justify them. With a pre-written rubric, you've already committed to *why* each piece exists.

**How it's implemented here:**

See `baselines/differentiation-rubric.md`. Seven items survived the "fourth iteration would find this" filter. Three got cut (XGBoost, dashboard charts, persisting rep feedback). Time-box per feature was also pre-committed.

**Reusable pattern:** the rubric is your honest map of where human judgment beats AI iteration. If you can't articulate it before coding, you don't have a defensible delta.

---

## 3. LLM-as-judge with pre-generated cache (so evaluators don't need an API key)

**The discipline:** when LLM outputs are part of the product (contextual actions, summaries, drafts), commit the outputs to the repo as a cache. The evaluator clones, installs, runs — no `ANTHROPIC_API_KEY` needed. The two paths that still need a live LLM degrade gracefully to a clear fallback message.

**Why it works:** evaluators bounce off "I'd need to set up an API key." Pre-generated cache turns LLM-output into static assets at eval time. The cache also serves as a regression-test corpus — if you change a prompt, you regenerate and diff.

**How it's implemented here:**

- `src/judge.py` — single entry point that hashes the input payload (prompt-determining fields), looks up `src/.judge_cache/{opp_id}_{hash}.json`, returns the cached action; on cache miss + no API access, returns `None` and the caller falls back to a template.
- `src/generate_judge_cache.py` — populates the cache. Runs once. Cost: ~$0.05 in Claude API, ~6 minutes wall time.
- Read-time validation rejects polluted cache entries (model second-guessing leaks, preamble text), so a partially-broken cache doesn't poison the demo.

**Reusable pattern:** any AI artifact where "did the LLM actually produce this?" matters should commit the actual LLM outputs. Cache invalidation by input-payload-hash keeps it honest.

---

## 4. Anchored time references (not `datetime.now()`)

**The discipline:** when your system reasons about "today" against a dataset with its own timeline, anchor `ref_date` to the dataset, not the wall clock. Show the anchor in a banner. Document the one-line swap for production.

**Why it works:** datasets age. The Maven CRM Sales Opportunities data is from 2017. If the system used `datetime.today()`, every open deal would classify as "ghost" and the brief would be empty. The fix is one line — `ref_date = max(close_date)` — but the *discipline* is detecting that the system has a hidden time dependency, then making the dependency explicit instead of letting it silently break.

**Why it generalizes:** any eval harness, regression test, or demo with a "today" concept has this bug. Hard-coding wall-clock time is silent rot.

**How it's implemented here:** `src/app.py` computes `ref_date` from `max(close_date)` in the loaded data and shows it in a ⓘ-hover banner at the top of the page. The banner explicitly explains the choice.

**Reusable pattern:** anything time-relative in an LLM/ML/eval pipeline gets its "today" anchor from the data, not from `time.time()`. Document the one-line swap.

---

## 5. Bugs documented with root cause (not just the fix)

**The discipline:** when you find a bug while building, write it down with the underlying cause — not just "fixed `row['product']` indexing." The root cause is what generalizes; the patch is local.

**Why it works:** patches rot (next refactor breaks them again). Root-cause notes tell future-you (and future readers) which *class* of bug to look for. The recurring patterns become checklist items for the next project.

**How it's implemented here:** see `BUGS.md` for the 8 bugs caught during the original build, each with: symptom, what *kind* of bug it was, why iterating-AI didn't catch it, and the fix.

**Reusable pattern:** keep a `BUGS.md` next to your code. Every bug you fix gets a one-paragraph note. After 3 projects, you have a personalized "things that always go wrong when I build AI features" checklist.

---

## Where these patterns sit in the broader portfolio

This repo is one of several where the same code-over-prompt discipline shows up:

- **eval-watch** ([github.com/aehirota/eval-watch](https://github.com/aehirota/eval-watch)) — a generic LLM-as-judge eval-harness scaffolder. Spiritual sibling of `judge.py` here.
- **account-research-agent** ([github.com/aehirota/account-research-agent](https://github.com/aehirota/account-research-agent)) — LangGraph ICP-fit account brief agent with hybrid disqualifier policy. Same "anchor judgments in deterministic code, use LLM only where it earns its keep" approach.
- **signal-monitor** ([github.com/aehirota/signal-monitor](https://github.com/aehirota/signal-monitor)) — typed buying-window signals; same code-enforced clamps pattern.
- **outbound-campaign-crew** ([github.com/aehirota/outbound-campaign-crew](https://github.com/aehirota/outbound-campaign-crew)) — CrewAI outbound generator with the same pre-flight eval pattern.

If you're reviewing this repo, the strongest single artifact for "does this person actually do this consistently?" is the combination of `baselines/` (proof of the baseline-then-exceed discipline), `src/judge.py` + `src/.judge_cache/` (proof of the pre-generated-cache discipline), and `BUGS.md` (proof of the root-cause discipline).

---

## Author

Anderson Hirota · [linkedin.com/in/andersonhirota](https://www.linkedin.com/in/andersonhirota/) · [gtmsystemslab.com](https://gtmsystemslab.com)
