import json

from llm_client import call_llm, has_api_key
from llm_utils import load_prompt



def interviewer_agent(profile, transcript, evaluation=None, use_llm=False):
    prompt = load_prompt("interviewer.md")

    if use_llm and has_api_key():
        user_prompt = f"""
Target role: {profile["target_role"]}
Background: {profile["background"]}
Focus area: {profile["focus_area"]}

Transcript so far:
{format_transcript_for_llm(transcript)}

Latest evaluation:
{evaluation}

Ask the next interview question.
"""
        return call_llm(prompt, user_prompt).strip()

    questions = get_fixed_questions(profile)

    if evaluation:
        strategy = evaluation["follow_up_strategy"]

        if strategy in ["simplify", "probe_deeper"]:
            if transcript and transcript[-1].get("is_follow_up"):
                next_main_question_number = count_main_questions(transcript)

                if next_main_question_number < len(questions):
                    return questions[next_main_question_number]

                return "Let's move to a final reflection. What is one thing you would practice before the real interview?"

            return choose_specific_follow_up(transcript)

    turn_number = count_main_questions(transcript)

    if turn_number < len(questions):
        return questions[turn_number]

    return "What is one thing you would improve before your real interview?"


def count_main_questions(transcript):
    count = 0

    for turn in transcript:
        if not turn.get("is_follow_up"):
            count += 1

    return count


def choose_specific_follow_up(transcript):
    if not transcript:
        return "Can you give one concrete example?"

    previous_question = transcript[-1]["question"].lower()

    if "feedback" in previous_question or "criticism" in previous_question:
        return "Think of one assignment, internship task, or project where someone suggested a change. What did you do next?"

    if "difficult teammate" in previous_question:
        return "Think of one group project or workplace situation. What made the teammate difficult, and how did you respond?"

    if "good fit" in previous_question:
        return "Pick one internship, project, or paper. What did you personally do, and why does it connect to this role?"

    if "technical project" in previous_question:
        return "Pick one website, dashboard, model, or app. What did it do, and what part did you build?"

    if "hardest technical problem" in previous_question:
        return "Think of one bug, error, or confusing technical issue. What was the problem?"

    if "test or validate" in previous_question:
        return "Even if it was simple, how did you check that the output was correct?"

    return "Let's simplify this. Can you give one concrete example?"


def evaluator_agent(answer, focus_area, question=None, profile=None, use_llm=False):
    prompt = load_prompt("evaluator.md")

    if use_llm and has_api_key():
        user_prompt = f"""
Target role: {profile["target_role"] if profile else "Unknown"}
Background: {profile["background"] if profile else "Not provided"}
Focus area: {focus_area}

Question:
{question}

Candidate answer:
{answer}

Evaluate the candidate's latest answer and return JSON only.
"""
        raw_response = call_llm(prompt, user_prompt)
        parsed_response = parse_json_response(raw_response)

        if parsed_response is not None:
            return normalize_evaluation(parsed_response)

        print("Evaluator LLM returned invalid JSON. Falling back to local evaluator.")

    label = evaluate_answer(answer, focus_area)
    return local_evaluation_from_label(label)


def local_evaluation_from_label(label):
    if label == "strong":
        return {
            "label": "strong",
            "scores": {
                "relevance": 4,
                "depth": 4,
                "clarity": 4,
                "role_fit": 4,
                "communication": 4,
            },
            "strengths": ["The answer had useful detail and role-relevant content."],
            "gaps": ["The answer could still include sharper metrics or outcomes."],
            "follow_up_strategy": "move_on",
        }

    if label == "okay":
        return {
            "label": "okay",
            "scores": {
                "relevance": 3,
                "depth": 3,
                "clarity": 3,
                "role_fit": 3,
                "communication": 3,
            },
            "strengths": ["The answer was relevant or partially complete."],
            "gaps": ["The answer needs more specific examples, actions, or results."],
            "follow_up_strategy": "probe_deeper",
        }

    return {
        "label": "weak",
        "scores": {
            "relevance": 2,
            "depth": 1,
            "clarity": 2,
            "role_fit": 2,
            "communication": 3,
        },
        "strengths": ["The candidate attempted to respond."],
        "gaps": ["The answer was too short, vague, or incomplete."],
        "follow_up_strategy": "simplify",
    }

def parse_json_response(raw_response):
    if not raw_response:
        return None

    cleaned = raw_response.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1 or end <= start:
        return None

    try:
        return json.loads(cleaned[start : end + 1])
    except json.JSONDecodeError:
        return None


def normalize_evaluation(evaluation):
    label = evaluation.get("label", "okay")

    if label not in ["weak", "okay", "strong"]:
        label = "okay"

    scores = evaluation.get("scores", {})
    normalized_scores = {}

    for score_name in ["relevance", "depth", "clarity", "role_fit", "communication"]:
        raw_score = scores.get(score_name, 3)

        try:
            score = int(raw_score)
        except (TypeError, ValueError):
            score = 3

        normalized_scores[score_name] = max(1, min(5, score))

    strategy = evaluation.get("follow_up_strategy", "probe_deeper")

    if strategy not in ["simplify", "probe_deeper", "move_on", "increase_difficulty"]:
        strategy = "probe_deeper"

    strengths = evaluation.get("strengths", [])
    gaps = evaluation.get("gaps", [])

    if not isinstance(strengths, list) or not strengths:
        strengths = ["The candidate attempted to respond."]

    if not isinstance(gaps, list) or not gaps:
        gaps = ["The answer could be more specific."]

    return {
        "label": label,
        "scores": normalized_scores,
        "strengths": strengths,
        "gaps": gaps,
        "follow_up_strategy": strategy,
    }


def coach_agent(transcript, profile=None, use_llm=False):
    prompt = load_prompt("coach.md")

    if use_llm and has_api_key():
        user_prompt = f"""
Target role: {profile["target_role"] if profile else "Unknown"}
Background: {profile["background"] if profile else "Not provided"}
Focus area: {profile["focus_area"] if profile else "Unknown"}

Transcript and evaluator notes:
{format_transcript_for_llm(transcript)}

Write the final coaching report.
"""
        return call_llm(prompt, user_prompt)

    return build_coaching_feedback(transcript)

def format_transcript_for_llm(transcript):
    lines = []

    for index, turn in enumerate(transcript, start=1):
        lines.append(f"Turn {index}")
        lines.append(f"Question: {turn['question']}")
        lines.append(f"Answer: {turn['answer']}")
        lines.append(f"Evaluation: {turn['evaluation']}")
        lines.append("")

    return "\n".join(lines)




def get_fixed_questions(profile):
    role = profile["target_role"]
    focus_area = profile["focus_area"].lower()

    if focus_area == "technical":
        return [
            f"Walk me through a technical project related to {role}.",
            "What was the hardest technical problem you faced?",
            "How did you test or validate your solution?",
        ]

    if focus_area == "behavioral":
        return [
            f"Tell me about an experience that makes you a good fit for {role}.",
            "Describe a time you handled feedback or criticism.",
            "Tell me about a time you worked with a difficult teammate.",
        ]

    if focus_area == "case":
        return [
            f"Imagine you are solving a business problem as a {role}. How would you structure it?",
            "What assumptions would you check first?",
            "What metric would you use to measure success?",
        ]

    return [
        f"Why are you interested in the {role} role?",
        "Tell me about a relevant project or experience.",
        "What is one skill you need to improve for this role?",
    ]


def evaluate_answer(answer, focus_area):
    answer_lower = answer.lower()
    word_count = len(answer.split())
    focus_area = focus_area.lower()

    if word_count < 5 or answer_lower in ["i dont know", "i don't know", "no", "idk"]:
        return "weak"

    if focus_area == "behavioral":
        behavioral_keywords = [
            "team",
            "feedback",
            "internship",
            "project",
            "learned",
            "improved",
            "handled",
            "challenge",
            "result",
            "because",
        ]

        keyword_matches = 0

        for keyword in behavioral_keywords:
            if keyword in answer_lower:
                keyword_matches += 1

        if word_count > 35 and keyword_matches >= 3:
            return "strong"

        if word_count > 15 and keyword_matches >= 1:
            return "okay"

        return "weak"

    technical_keywords = [
        "data",
        "model",
        "test",
        "train",
        "metric",
        "accuracy",
        "validate",
        "deploy",
        "dashboard",
        "api",
        "database",
        "frontend",
        "backend",
        "power bi",
        "live data",
        "data source",
        "revenue",
        "plugin",
        "stakeholder",
        "stakeholders",
        "connection",
        "errors",
    ]

    keyword_matches = 0

    for keyword in technical_keywords:
        if keyword in answer_lower:
            keyword_matches += 1

    if word_count > 30 and keyword_matches >= 3:
        return "strong"

    if word_count > 12 and keyword_matches >= 1:
        return "okay"

    return "weak"


def build_coaching_feedback(transcript):
    labels = []
    all_strengths = []
    all_gaps = []

    score_totals = {
        "relevance": 0,
        "depth": 0,
        "clarity": 0,
        "role_fit": 0,
        "communication": 0,
    }

    for turn in transcript:
        evaluation = turn["evaluation"]
        labels.append(evaluation["label"])

        for strength in evaluation["strengths"]:
            all_strengths.append(strength)

        for gap in evaluation["gaps"]:
            all_gaps.append(gap)

        for score_name in score_totals:
            score_totals[score_name] += evaluation["scores"][score_name]

    total_turns = len(transcript)

    average_scores = {}

    for score_name, total in score_totals.items():
        average_scores[score_name] = round(total / total_turns, 1)

    strong_count = labels.count("strong")
    okay_count = labels.count("okay")
    weak_count = labels.count("weak")

    feedback = "\nFinal Coaching Feedback\n"
    feedback += "=" * 40 + "\n"

    if strong_count > weak_count:
        feedback += "Overall: You showed some interview readiness, but answers can still be sharper.\n"
    elif weak_count > strong_count:
        feedback += "Overall: You need more preparation and more concrete examples before the real interview.\n"
    else:
        feedback += "Overall: You are in the middle. Some answers were okay, but they need more depth.\n"

    feedback += "\nScorecard:\n"
    for score_name, average in average_scores.items():
        feedback += f"- {score_name}: {average}/5\n"

    feedback += "\nStrengths:\n"
    unique_strengths = []

    for strength in all_strengths:
        if strength not in unique_strengths:
            unique_strengths.append(strength)

    for strength in unique_strengths[:3]:
        feedback += f"- {strength}\n"

    feedback += "\nGaps:\n"
    unique_gaps = []

    for gap in all_gaps:
        if gap not in unique_gaps:
            unique_gaps.append(gap)

    for gap in unique_gaps[:3]:
        feedback += f"- {gap}\n"

    feedback += "\nPractice Plan:\n"
    feedback += "- Prepare 2 project stories using: problem, action, result.\n"
    feedback += "- Prepare 2 behavioral stories using the STAR method.\n"
    feedback += "- Practice explaining one technical challenge with context, action, and result.\n"
    feedback += "- Add measurable impact wherever possible, such as time saved, accuracy improved, or users helped.\n"

    return feedback
