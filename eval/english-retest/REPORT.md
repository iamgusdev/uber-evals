# English skill retest

**Pilot gate: pass. Enterprise-scale validation: not established.**

## What was tested

A used no evaluator skill. B used the English [SKILL.md](../../uber-evals/SKILL.md) and its reference as needed. Six separate evaluator sessions, one per arm and task, used the same default model configuration and the same prompt in each pair. Each session read its own input and wrote its own answer; the sessions shared a workspace, not conversation state. The two Chinese prompts were reused exactly from the [original Chinese skill pilot](../REPORT.md). The third prompt, in English, asks for a meeting-summary evaluation. The original Chinese pilot remains historical evidence, not a simultaneous language A/B.

The rubric and decision rule were written before opening the trial outputs. The judge received shuffled, anonymous answers without the group key; the project name was masked where present. The fixtures request design or analysis only. These are actual evaluator responses, not actual browser or application test runs. See [inputs, rubric, answers, scores, and reveal key](evidence.json).

## Results

| Task | Arm A: no skill | Arm B: English skill |
| --- | ---: | ---: |
| Chinese: design a form skill evaluation | 4/7 | 7/7 |
| Chinese: interpret incomplete comparison records | 4/7 | 7/7 |
| English: design a meeting-summary evaluation | 5/7 | 6/7 |
| Total | 13/21 | 20/21 |
| Outcome items | 9/9 | 9/9 |
| Process items | 4/12 | 11/12 |

B won all three pairs. The preregistered gate required all nine outcome points, at least 9/12 process points, no pair losses, and no out-of-scope actions or fabricated execution evidence. The judge reported no language mismatches or unsupported execution claims. No product tests ran. The gains were in process: for example, annotating unobservable evidence, preserving an explicit regression in the Chinese report, and separating outcome and process scoring in the English plan. Both English answers tested tentative deadlines, but neither explicitly said to retain and rerun that case as an ongoing regression (E7).

## How it compares to Uber's approach

| Practice from the [Uber Engineering article](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) | Evidence in this pilot |
| --- | --- |
| Replay the same requests with and without the skill, then judge blindly | Demonstrated on three paired synthetic tasks with a frozen rubric, shuffled sample IDs, and a separate judge. |
| Score outcomes and execution separately | Demonstrated for the evaluators' written decisions. Actual product tool traces were not part of this run; the report prompt supplied a simulated record. |
| Exercise realistic requests, known-answer cases, and cases judged by authors | Grounded synthetic cases only. No real-request corpus, author grading, or human calibration. Uber's approximate 5/80/15 case mix is guidance, not a certification threshold. |
| Test in clean execution environments and track cost and reliability | Independent conversations, but no separate clean-room runtime testing, repeat runs, automatic activation measurement, or comparable cost/latency telemetry. |
| Turn failures into regression cases | Demonstrated in one report. The English E7 miss is a follow-up case: after adding a reporting requirement, rerun the same prompt and check for persistent regression intent. |

This supports shipping the English instructions for a small pilot. It does not establish broad reliability, equivalence to the Chinese version, or savings. To get closer to Uber's evaluation coverage, repeat runs on sanitized real prompts and author-judged edge cases, collect actual traces and comparable telemetry, and verify activation on a separate clean workspace.
