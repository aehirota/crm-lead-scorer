# Bugs found during build (with root cause)

The discipline: every non-trivial bug gets a paragraph here — symptom, *class* of bug, why prior AI iterations didn't catch it, and the fix. Patches rot; root causes generalize.

These 8 bugs were caught during the original build of the lead scorer. They are notes-to-future-self for any LLM-over-data project, not just this one.

---

### 1. `row['product']` on a `pd.itertuples()` namedtuple

**Symptom:** runtime `TypeError: tuple indices must be integers or slices, not str` in baseline-v3 when the user clicked the "Why this score?" expander on any row.

**Class of bug:** code path only reachable through a UI action that AI self-critique never exercises. Three iterations of AI self-critique didn't catch it because none of them simulated the click.

**Root cause:** `pd.itertuples()` returns named tuples, not dicts. Accessing by string key looks identical to dict access in code review but raises at runtime. The fix is `row.product`, but the *lesson* is that AI is reliable at refactor and architecture, weak at mentally exercising paths that need to be hit to fail.

**Fix:** dot-access; also added a smoke-test path that simulates clicking through.

**Generalize:** UI-triggered paths need explicit smoke tests. AI review is structural; it doesn't simulate clicks.

---

### 2. 100 % ghost on first smoke test

**Symptom:** the brief rendered empty. Every open deal was classified as "ghost" (>3× the empirical close window stale).

**Class of bug:** silent time-anchor rot. The system uses `datetime.today()` to compute "days in pipeline," but the dataset is from 2017. Wall-clock time meant every open deal was 8+ years stale.

**Root cause:** any system that reasons about "today" against fixed-timeline data has this bug. If you don't see it in dev, you'll see it in eval the moment the dataset gets old enough.

**Fix:** `ref_date = max(close_date)` from the data itself; surfaced in a banner so users see the anchor instead of being surprised.

**Generalize:** any time-relative analytic over a snapshot dataset MUST anchor "today" to the data. Hard-coded `time.time()` / `datetime.now()` is silent rot. (This is also methodology #4 in `METHODOLOGY.md`.)

---

### 3. LLM second-guessing its own answers in the cache

**Symptom:** the first batch of judge-cache outputs looked like:

> Push the bundle multi-product close on the Acme account given 4 other open deals.
>
> Wait — that's not the task. Let me reconsider.

The model produces the correct sentence, then reflects out loud and contaminates the output. Caching that file makes the contamination permanent.

**Class of bug:** LLM output is multi-modal — answer + meta-talk. Naïve `result.stdout` capture takes everything.

**Root cause:** there is no enforced boundary between "the answer" and "the model thinking." You have to impose one.

**Fix:** `_extract_first_sentence()` — strips common prefixes, cuts at first paragraph break, keeps only the first line. Plus a `_is_clean_action()` validator that rejects entries starting with "wait", "let me", "actually,", "here's", etc. Applied on both write and read so existing polluted cache entries fail silently and the caller falls back to a template.

**Generalize:** if you're caching LLM output, validate at write time *and* read time. Past-you wrote dirty cache entries; future-you should drop them on read.

---

### 4. Manager prompt instability (PT/EN drift)

**Symptom:** some manager-LLM-judge outputs came back in Portuguese even though the prompt was in English. Specifically, account names that read as Portuguese-sounding (like "Plussunin") triggered the model to switch language mid-sentence.

**Class of bug:** prompt language not strongly anchored against entity names that bias the model.

**Root cause:** model picks up local-language signals from inputs (names, sectors). Without a hard "respond in English" instruction, it follows the strongest signal in the context.

**Fix (deliberate non-fix):** the output was correct in content; the PT/EN drift was coherent for a Brazilian business context. Kept it as a judgment call. Documented in the process log instead of suppressing. The right fix in a different context would be an explicit `Respond in English only` line in the prompt.

**Generalize:** sometimes "the bug" is a feature in disguise. Make the call deliberately; document it. Silent fixes erase the choice.

---

### 5. Manager mode was read-only (architectural gap)

**Symptom:** found in review, not test. The Manager mode displayed must-acts but offered no way for the manager to *act* on them from inside the app. Contradicts the thesis ("manager as player, not orchestrator").

**Class of bug:** architectural inconsistency between the thesis and the implementation. Caught only by re-reading the rubric after implementation.

**Root cause:** product-tier alignment drift. The Rep mode had marking and outcome notes; the Manager mode was a dashboard. The thesis said both should be operational.

**Fix:** added an action layer — `src/actions.py` with file-based audit log, UI for done/defer/skip/help on must-acts, coaching-note LLM-pre-fill + send, approve/reject for redistribution. Brief shrinks as decisions are taken.

**Generalize:** when you have a thesis ("X is also a player, not just a viewer"), check every tier against it before shipping. The gaps usually live at the tiers you spent less time on.

---

### 6. Rep mode was also read-only (same architectural gap, mirror image)

**Symptom:** same as bug 5, but on the Rep side. Found one tier later in review.

**Class of bug:** when you fix a category-of-bug on one side, *immediately* check the mirror side.

**Root cause:** I implemented the action layer for Manager first because it was the more interesting tier. Rep mode kept the older read-only render until review caught it.

**Fix:** mirror the action layer on Rep mode. Re-used `actions.py` by parameterizing `actor` (audit log file-based isolated per actor). About 40 lines.

**Generalize:** sibling fixes. A bug on one side of a symmetric system usually has a sibling on the other side. Look immediately.

---

### 7. Free-text "Delegate" would have polluted the audit log

**Symptom:** considered adding a 🤝 Delegate action to the must-act UI ("delegate to another manager / rep / Deal Desk / SE"). Free-text input would have made entries like `Delegated to: Tom` useless downstream — no structure, no metric, no follow-up.

**Class of bug:** action types without typed vocabulary degrade audit-log value to noise.

**Root cause:** every action verb in a system needs a typed object schema. Free text is fine for *content* (outcome notes, help-request descriptions) but not for *referents* (who/what/where).

**Fix (deliberate non-build):** Delegate dropped. Documented as v2 work blocked on org-aware target picker (people directory + typed roles).

**Generalize:** action types only earn their place when the vocabulary they reference is typed. Free-text referents are noise. Ship 3 sharp actions over 4 muddy ones.

---

### 8. Cross-tier flow gap (rep → manager)

**Symptom:** Done/Defer/Skip cover status but not "I need help." Rep with a deal blocked on manager-level authority/relationship/pricing had no honest action — Defer is a lie (they're not going to fix it), Skip is a lie (it's important).

**Class of bug:** missing channel in a bidirectional system. Manager → Rep existed (coaching, redistribution); Rep → Manager didn't.

**Root cause:** the manager-as-player thesis implied bidirectional flow, but I only built one direction first.

**Fix:** 🆘 Request manager help — free-text *content* (semantically valid here — describes the ask, not a typed reference). Request appears live in Manager mode between Must-acts and Critical reps. Manager acknowledges (takes the deal) or dismisses with a reason that flows back to the rep. Same audit log infra.

**Generalize:** any bidirectional system needs both directions wired before "v1." Half-wired is misleading; the absence of a path silently routes work into Skip/Defer.

---

## Patterns that recur

After 8 bugs, three recurring themes:

1. **UI-triggered paths need real smoke tests.** AI review is good at structure, weak at click-paths. Anything reachable only via interaction needs to be exercised.
2. **Anything time-relative MUST anchor "today" to the data.** Wall-clock time silently rots. (Bug 2.)
3. **Sibling-check.** Fix a bug on one tier; immediately look for the mirror on the other tier. (Bugs 5 + 6.)
