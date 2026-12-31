---
name: local-llm-evaluation
description: "Use when comparing local LLMs, quantizations or prompts."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [llm, evaluation, benchmark, local]
---

# Fair Local LLM Evaluation

Compare models so that the result means something: same questions, frozen settings, every answer kept.

## When to Use

- Comparing local models, quantizations, prompts or settings.
- Writing or revising a question bank or scoring sheet.
- Not for reading published benchmarks. If the user only asks for research or a new bank, do not start or call a model.

## 1. Agree on the question

- Same checkpoint at two quantizations tells you about quantization. Two setups on the same machine tell you which to deploy. Do not mix the two conclusions.
- Get approval for the number of calls and retries before running anything.
- Ask the endpoint which model is loaded (`GET /v1/models`). Similar names do not prove the same weights.

## 2. Freeze before the first call

Write down and do not change: bank version and hash, system prompt, chat template, sampling, seeds, context and output limits, reasoning effort, concurrency, timeout, retry rule.

- Check that each setting takes effect. A server may accept a field and ignore it, and two effort names may render the same prompt.
- Use a fresh conversation per question, with no tools and no memory.
- Send only the question. Keep answers and rubrics in a separate file.
- Temperature 0 and a fixed seed help, but do not guarantee the same output.

## 3. Write good questions

- Balance topics and difficulty, and give each question a unique ID.
- State everything that is graded: format, units, rounding, what to do with missing data.
- Accept every equivalent correct answer. Split the rubric into separate 0/1 criteria.
- Make shortcuts fail. If sorting matters, give input in the wrong order.
- Call difficulty "designed" until real results support it.

## 4. Run

- Save each attempt under its own filename: rendered input, raw output, stop reason, time. Never overwrite a failed attempt.
- Keep these apart: wrong answer, empty or cut-off answer, and infrastructure failure. Only the first two say something about the model.
- Do not pick the best of several tries unless that was the rule from the start.
- When testing several models in turn, confirm that the previous one is unloaded before starting the next.
- If the user stops the run, stop calls and retries at once. Report partial results as partial.

## 5. Grade

- Use code for numbers and formats; parse decimals exactly. Judge language answers by meaning, not style.
- Hide the model name and the reasoning from whoever grades.
- Run model-written code only in a sandbox with no network, limited time and memory, and no user data.
- If a rubric turns out to be wrong, keep the original score, report the defect, and fix it in a new version.

## 6. Report

- Give scores by topic, plus how many questions passed every repeat. A higher average with fewer stable passes is a trade-off.
- Report speed separately from quality.
- Repeats of one question are not independent samples. Do not claim significance from totals.
- Compare only identical questions and versions. A changed bank means a new baseline.
- Do not keep a prompt or setting because of one better run. Test it again on fresh runs, since some answers flip by chance.
- For images, confirm from the saved requests that images were sent. A text-only run says nothing about vision.
- State what was not tested.

## Verification

- Number of saved attempts equals questions × repeats × models, or the gap is explained.
- Every score traces back to a saved raw answer.
- The bank hash after the run equals the hash before it.
