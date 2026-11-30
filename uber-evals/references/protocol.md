# Paired evaluation protocol and report template

Based on [Uber Engineering's evaluation practices](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/). Uber describes a mix of roughly 5% cases with fixed expected results, 80% real prompts scored on execution, and 15% author-judged cases. This is an example from a large deployment, not a requirement.

## Before running

- For each case, record its ID, exact input, initial state, observable expectations, outcome and execution criteria, and critical failure conditions. Give participants only the input and context they need; reserve expected answers for the judge.
- Run both arms in fresh sessions and clean workspaces. Give Arm B no extra files, specs, or prompts beyond the target skill and its resources. Hide group labels, directory names, and model self-reports from the judge. If you have only one session or the judge has seen the labels, disclose that limitation; do not claim isolation or blinding.
- Start with one to three pairs for a pilot. For stronger evidence, cover different scenarios and repeat each arm equally. Record model, settings, tools, source revision, skill version, attempts, and unfinished trials. Keep conditions fixed where possible, stop when each arm reaches its budget, and report the cutoff.

## Scoring

- Score outcomes item by item as pass, fail, or unknown, backed by an output, assertion, or artifact. Score execution independently using its trace; accept different valid tool paths.
- Count only comparable pairs toward wins, ties, and losses. List unscorable pairs separately. Missing logs do not establish what the agent did or whether it worked.
- Include timing, tool calls and errors, tokens, or cost only when collected under comparable conditions. Do not infer cost from answer length or tool count. Always give denominators and counts of unscored items.
- On non-trigger cases, verify whether the skill actually loaded from invocation logs. Wording alone cannot establish automatic activation. Mark activation unknown if it cannot be observed.
- For a verified failure, capture the input, environment, actual output, expected behavior, evidence, and the place to fix it. Consider adding a constraint or script if the same failure recurs.

## Report template

- Target and version:
- Method, budget, and controls:
- Run, not run, and unscored:
- Per case: ID, anonymous sample, outcome score, execution score, critical issue, and evidence
- After revealing groups: passes/eligible cases for A and B, B's wins/ties/losses, and number of incomparable pairs
- Conclusions: what to keep, what to change, and what the evidence cannot support
- Regression: which cases to rerun with the same inputs and scoring rules
