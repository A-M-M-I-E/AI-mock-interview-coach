# Project Explanation Notes

Use this file to collect talking points for explaining the project.

## Core Summary

- I built an AI Mock Interview Coach that runs a short interview for a target role and gives structured feedback.
- The candidate provides a target role, background, and focus area.
- The system asks adaptive questions, evaluates answers, and produces a final coaching report.

## Agents

- The interviewer agent asks questions and follow-ups.
- The evaluator agent scores answers across relevance, depth, clarity, role fit, and communication.
- The coach agent summarizes the whole interview into strengths, gaps, scorecard, and practice tasks.

## Orchestration

- Orchestration is the control flow between agents.
- The app asks a question, collects an answer, evaluates the answer, stores the transcript, and uses the evaluator's strategy to decide the next question.
- The evaluator's `follow_up_strategy` directly influences the interviewer.

## Local Mode And LLM Mode

- Local mode uses rule-based logic so the project can run without any API key.
- LLM mode uses the same agent structure and prompt files when an API key is available.
- This keeps the app demo-friendly while still showing how the AI-backed version works.

## OpenRouter Free Model Choice

- I used OpenRouter's OpenAI-compatible API instead of the paid OpenAI API because I needed a free option.
- The code uses the Python OpenAI SDK but points it to OpenRouter with `base_url="https://openrouter.ai/api/v1"`.
- The model is `openrouter/free`, which routes to available free models.
- The environment variable is `OPENROUTER_API_KEY`.
- Free model availability and quality can vary, so local mode remains as a fallback.

## Structured Evaluator Output

- The evaluator returns a structured dictionary/JSON-style object instead of only saying good or bad.
- It includes a label, scores, strengths, gaps, and follow-up strategy.
- This allows the interviewer to adapt and the coach to produce a scorecard.

## LLM Mode Test Result

- I tested the project in LLM mode using OpenRouter's `openrouter/free` model.
- The interviewer generated role-specific behavioral questions for a data analyst candidate.
- The evaluator correctly marked vague answers as weak and detailed stakeholder/data-dashboard answers as strong.
- After strong answers, the interviewer increased difficulty by asking for more detail about metrics and tradeoffs.
- The coach generated a final markdown report with readiness, strengths, gaps, a practice plan, and a better answer pattern.
- One evaluator call returned invalid JSON, but the app did not crash because it fell back to the local evaluator.
- This showed why robust parsing and fallback logic are important when using LLMs, especially free models with variable formatting.

## Prompt Polish After Testing

- During LLM testing, some interviewer questions included formatting artifacts like labels, quotation marks, or missing spaces.
- I tightened the interviewer prompt to return only one clean question without labels, quotes, or markdown.
- This improves the user-facing interview experience without changing the architecture.

## Design Tradeoffs

- The local evaluator is simple and keyword-based, so it can miss nuance.
- The LLM version should understand answers better, but it depends on API availability.
- The CLI is simple, but it is enough for a proof of concept.
- RAG and web search were skipped because the assignment's core challenge is multi-agent orchestration and prompt design.
