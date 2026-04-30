# AI Mock Interview Coach

An AI-first prototype that runs a short adaptive mock interview for a target role and gives structured coaching feedback at the end.

The candidate provides:
- target role
- short background or resume snippet
- focus area: behavioral, technical, case, or mixed

The system conducts a 5-7 turn interview, adapts based on answer quality, evaluates answers across multiple dimensions, and produces a final coaching report.

## Features

- CLI-based mock interview experience
- Multi-agent architecture with interviewer, evaluator, and coach agents
- Adaptive follow-up questions for weak or vague answers
- Structured evaluator output with scores, strengths, gaps, and follow-up strategy
- Final coaching report with scorecard and practice plan
- Local rule-based mode that works without an API key
- Optional LLM-ready mode using prompt files and OpenRouter's free model router

## Setup

Requirements:
- Python 3.10 or newer
- `pip`

Create and activate a virtual environment:

```bash
python -m venv .venv
```

PowerShell:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Optional for LLM mode:

```bash
set OPENROUTER_API_KEY=your_openrouter_key_here
```

PowerShell:

```powershell
$env:OPENROUTER_API_KEY="your_openrouter_key_here"
```

## Run

Local mode:

```bash
python main.py
```

LLM mode:

```bash
python main.py --llm
```

If `--llm` is used but no API key is set, the app falls back to local mode.

LLM mode uses OpenRouter's OpenAI-compatible API with:

```text
model="openrouter/free"
```

## Architecture

The project uses three agents with distinct responsibilities.

### Interviewer Agent

The interviewer asks role-specific questions and follow-ups.

Responsibilities:
- ask one question at a time
- use the candidate profile and focus area
- ask simpler follow-ups for weak answers
- move on after repeated weak follow-up answers
- avoid giving feedback during the interview

Prompt file:

```text
prompts/interviewer.md
```

### Evaluator Agent

The evaluator scores each answer and decides what should happen next.

It returns structured data:

```json
{
  "label": "weak",
  "scores": {
    "relevance": 2,
    "depth": 1,
    "clarity": 2,
    "role_fit": 2,
    "communication": 3
  },
  "strengths": ["The candidate attempted to respond."],
  "gaps": ["The answer was too short, vague, or incomplete."],
  "follow_up_strategy": "simplify"
}
```

Prompt file:

```text
prompts/evaluator.md
```

### Coach Agent

The coach reads the full transcript and evaluator notes to generate final feedback.

The final report includes:
- overall readiness
- scorecard
- strengths
- gaps
- practice plan

Prompt file:

```text
prompts/coach.md
```

## Orchestration Flow

The interview session controls the flow between agents:

```text
Collect candidate profile
Ask interviewer for next question
Collect candidate answer
Send answer to evaluator
Store question, answer, and evaluation
Use evaluator strategy to decide next question
Repeat for 5-7 turns
Send transcript to coach
Print final feedback
```

The evaluator influences the interviewer through `follow_up_strategy`, such as:

```text
simplify
probe_deeper
move_on
increase_difficulty
```

## Key Design Decisions

### Rule-Based First

I first built a local rule-based version to understand and test the interview flow before connecting an LLM.

This made the orchestration easier to debug.

### Multi-Agent Separation

The interviewer, evaluator, and coach are separate because each has a different role.

This keeps prompts clearer and makes the system easier to improve.

### Structured Evaluation

The evaluator returns structured data instead of plain text.

This lets the orchestrator reliably use scores and follow-up strategy.

### Local And LLM Modes

The app can run without an API key using local logic.

If an OpenRouter API key is available, the same agent structure can call an LLM using the prompt files.

### Handling Messy Input

The app validates focus area input so typos do not silently create the wrong interview type.

It also handles weak answers like "I don't know" by asking simpler follow-ups.

### Robust LLM Fallback

Free LLM models can occasionally return malformed JSON or unexpected formatting.

The evaluator includes JSON parsing safeguards and falls back to local evaluation if the LLM response cannot be parsed.

## Limitations

- The local evaluator is rule-based and cannot fully understand nuanced answers.
- The LLM mode is implemented with OpenRouter's free model router, but it still depends on having an OpenRouter API key and available free-model capacity.
- Free model responses may vary in formatting and quality, so fallback logic is included.
- The current CLI is simple and not a polished web UI.
- Role-specific depth could be improved with RAG or curated question banks.
- The system needs more real candidate testing for calibration.

## Example Transcripts

See:

```text
examples/strong_candidate.md
examples/weak_candidate.md
examples/edge_case_candidate.md
```

## Project Explanation Notes

See:

```text
project_explanation_notes.md
```

This file contains design notes and talking points for explaining the project.
