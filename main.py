import argparse
from llm_client import has_api_key


from agents import interviewer_agent, evaluator_agent, coach_agent

def collect_candidate_profile():
    print("Welcome to the Mock Interview Coach")
    print("First, tell me what kind of interview you want to practice.\n")

    target_role = input("Target role: ").strip()
    background = input("Short background/resume snippet: ").strip()
    valid_focus_areas = ["behavioral", "technical", "case", "mixed"]

    while True:
        focus_area = input("Focus area (behavioral/technical/case/mixed): ").strip().lower().replace("\\", "")

        if focus_area in valid_focus_areas:
            break

        print("Please enter one of: behavioral, technical, case, mixed")


    return {
        "target_role": target_role,
        "background": background,
        "focus_area": focus_area,
    }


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
    ]

    keyword_matches = 0

    for keyword in technical_keywords:
        if keyword in answer_lower:
            keyword_matches += 1

    if word_count > 35 and keyword_matches >= 3:
        return "strong"

    if word_count > 15 and keyword_matches >= 1:
        return "okay"

    return "weak"


def choose_follow_up(question, answer, evaluation):
    question_lower = question.lower()

    if evaluation == "weak":
        if "technical project" in question_lower:
            return "Think of any website, app, assignment, or small coding project. What did it do, and what part did you build?"

        if "hardest technical problem" in question_lower:
            return "Think of one bug, error, or confusing concept you faced while coding. What was the issue?"

        if "test or validate" in question_lower:
            return "Even if it was simple, how did you check that your code or output was working correctly?"

        if "feedback" in question_lower or "criticism" in question_lower:
            return "Think of a class project, internship, or assignment. Did anyone suggest a change to your work? What did you do after that?"

        if "difficult teammate" in question_lower:
            return "Think of any group project. Was there a teammate who missed work, disagreed, or communicated poorly? How did you respond?"

        if "good fit" in question_lower:
            return "Pick one project, course, internship, or personal experience. What did you do that connects to this role?"

        return "Let's make that easier. Can you give one small example related to this?"

    if evaluation == "strong":
        return "Good answer. Can you go one level deeper and explain the tradeoff, result, or impact?"

    return None



def run_interview(profile, use_llm=False):

    transcript = []
    latest_evaluation = None
    max_turns = 6

    print("\nStarting interview.\n")

    while len(transcript) < max_turns:
        question = interviewer_agent(
            profile,
            transcript,
            latest_evaluation,
            use_llm=use_llm,
        )


        print(f"Interviewer: {question}")
        answer = input("Candidate: ").strip()

        evaluation = evaluator_agent(
            answer,
            profile["focus_area"],
            question=question,
            profile=profile,
            use_llm=use_llm,
        )

        print(f"Evaluator: {evaluation['label']}")

        print()

        is_follow_up = question not in [
            f"Walk me through a technical project related to {profile['target_role']}.",
            "What was the hardest technical problem you faced?",
            "How did you test or validate your solution?",
            f"Tell me about an experience that makes you a good fit for {profile['target_role']}.",
            "Describe a time you handled feedback or criticism.",
            "Tell me about a time you worked with a difficult teammate.",
            f"Imagine you are solving a business problem as a {profile['target_role']}. How would you structure it?",
            "What assumptions would you check first?",
            "What metric would you use to measure success?",
            f"Why are you interested in the {profile['target_role']} role?",
            "Tell me about a relevant project or experience.",
            "What is one skill you need to improve for this role?",
        ]

        transcript.append({
            "question": question,
            "answer": answer,
            "evaluation": evaluation,
            "is_follow_up": is_follow_up,
        })


        latest_evaluation = evaluation

    return transcript


def print_transcript(profile, transcript):
    print("\nInterview complete.")
    print("=" * 40)
    print(f"Target role: {profile['target_role']}")
    print(f"Focus area: {profile['focus_area']}")
    print("=" * 40)

    for index, turn in enumerate(transcript, start=1):
        print(f"\nTurn {index}")
        print(f"Interviewer: {turn['question']}")
        print(f"Candidate: {turn['answer']}")

        evaluation = turn["evaluation"]
        print(f"Evaluation: {evaluation['label']}")
        print(
            f"Scores: relevance={evaluation['scores']['relevance']}, "
            f"depth={evaluation['scores']['depth']}, "
            f"clarity={evaluation['scores']['clarity']}, "
            f"role_fit={evaluation['scores']['role_fit']}, "
            f"communication={evaluation['scores']['communication']}"
        )



def coach_candidate(transcript):
    strong_count = 0
    okay_count = 0
    weak_count = 0

    for turn in transcript:
        if turn["evaluation"] == "strong":
            strong_count += 1
        elif turn["evaluation"] == "okay":
            okay_count += 1
        elif turn["evaluation"] == "weak":
            weak_count += 1

    print("\nFinal Coaching Feedback")
    print("=" * 40)

    if strong_count > weak_count:
        print("Overall: You gave some strong answers and showed good interview readiness.")
    elif weak_count > strong_count:
        print("Overall: You need more preparation before this interview.")
    else:
        print("Overall: You are in the middle. Some answers were okay, but they need more depth.")

    print("\nStrengths:")
    if strong_count > 0:
        print("- You gave at least one detailed answer with useful information.")
    if okay_count > 0:
        print("- You were able to answer some questions partially.")
    if strong_count == 0 and okay_count == 0:
        print("- You completed the interview, which gives us a starting point.")

    print("\nGaps:")
    if weak_count > 0:
        print("- Some answers were too short or unclear.")
        print("- You need more concrete examples from projects, internships, classes, or personal work.")
    if strong_count == 0:
        print("- No answer was detailed enough to be considered strong yet.")

    print("\nPractice Plan:")
    print("- Prepare 2 project stories using: problem, action, result.")
    print("- Prepare 2 behavioral stories using the STAR method.")
    print("- Practice explaining one technical challenge in detail.")



def main():
    parser = argparse.ArgumentParser(description="AI Mock Interview Coach")
    parser.add_argument("--llm", action="store_true", help="Use OpenRouter LLM agents if OPENROUTER_API_KEY is set")
    args = parser.parse_args()

    use_llm = args.llm

    if use_llm and not has_api_key():
        print("LLM mode requested, but OPENROUTER_API_KEY is not set. Falling back to local mode.")
        use_llm = False

    if use_llm:
        print("Running in LLM mode.\n")
    else:
        print("Running in local rule-based mode.\n")

    profile = collect_candidate_profile()
    transcript = run_interview(profile, use_llm=use_llm)
    print_transcript(profile, transcript)
    feedback = coach_agent(transcript, profile=profile, use_llm=use_llm)
    print(feedback)



if __name__ == "__main__":
    main()
