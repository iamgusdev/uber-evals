# Paired ablation protocol and report template

Based on [Uber Engineering's evaluation practices](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/). Uber uses roughly 5% golden cases with fixed expected outputs, 80% real prompts scored on execution trajectory, and 15% author-judged edge cases. Treat that mix as a reference for large suites, not a quota for small pilots.

## Before running

- Run `python3 scripts/uber_eval.py lint <target_skill_dir>` to verify `SKILL.md` has valid frontmatter, stays under 500 lines, and has no broken relative links.
- For each case, record its ID, exact input, initial workspace state, observable expectations, outcome criteria, trajectory criteria, deterministic checks (compile, unit/architecture tests, static grep), and critical failure conditions.
- For guardrail/refusal cases (such as stopping when required prerequisites like DB DDL are missing), define the expected stop-and-ask behavior as an explicit outcome pass so judges do not mark compliant refusals as incomplete.
- Run both arms in fresh sessions and clean isolated workspaces. Give Arm B no extra files, specs, or prompts beyond the target skill and its resources.
- Keep conditions fixed across arms: same model, tools, permissions, and budget. Record source revision, skill version, attempts, and unfinished trials. Start with 1 to 3 pairs for a pilot before scaling up.

## Blinding and scoring

- Strip arm labels, directory names, and model self-reports before subjective review. Run `python3 scripts/uber_eval.py blind <trials.json> --out-dir <eval_dir>` to generate `blind.json` and `reveal.json`.
  - `trials.json` item: `{"case_id": "C1", "arm": "A", "output": "...", "trace": "...", "tool_calls": 4, "tool_errors": 0, "duration_ms": 900, "cost": 0.02}` (only `case_id` and `arm` are required).
- Score `outcome` and `process` (trajectory) independently as `pass`, `fail`, `unknown`, or `not_run`. Missing logs mean `unknown`, never `pass`.
- Run deterministic assertions first; accept any valid tool trajectory that satisfies the constraints.
- On non-trigger cases, verify from invocation logs whether the target skill loaded. Wording alone cannot prove automatic activation; mark activation `unknown` if logs are unavailable.
- Run `python3 scripts/uber_eval.py summarize <scores.json> <reveal.json>` to compute per-arm pass rates with denominators, paired wins/ties/losses, incomparable pairs, and comparable trajectory metrics (`tool_calls`, `tool_errors`, `duration_ms`, `cost`). Never infer cost from answer length.
  - `scores.json` item: `{"sample_id": "S1", "outcome": "pass", "process": "pass", "critical": false}` (`critical` is optional).

## Failure taxonomy and papercut loop

Record recurring execution friction ("papercuts") during trials or daily runs using this entry shape, then classify every verified failure before editing the skill:

```json
{"case_id": "P-01", "skill_version": "v1", "symptom": "what blocked or looped", "trace_excerpt": "tool or step", "suggested_fix": "rule or script change"}
```

| Failure class | Observation | Recommended skill action |
| --- | --- | --- |
| Trigger miss | Skill did not load on an intended prompt | Clarify `description` triggers and keywords |
| False positive | Skill loaded or applied rules on a non-trigger case | Narrow `description` scope and state explicit exemptions |
| Instruction ignored | Skill loaded, but agent violated a rule or trajectory | Move critical guardrails higher, add concrete do/don't examples, or enforce via script/check |
| Context bloat | Agent missed rules amid long or conflicting prose | Trim redundant text and move details into `references/` |

## Report template

- Target and version:
- Method, budget, and controls:
- Run, not run, and unscored:
- Per case: ID, anonymous sample, outcome score, trajectory score, critical issue, and evidence
- After revealing groups: passes/eligible cases for A and B, B's wins/ties/losses, incomparable pairs, and comparable trajectory metrics (tool calls, tool errors, duration, cost)
- Failure taxonomy and papercuts: what to keep, what to change, and what the evidence cannot support
- Regression cases:

| ID | Minimal reproducible input | Expected behavior | Evidence source | Target fix location |
| --- | --- | --- | --- | --- |
