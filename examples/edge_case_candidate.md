# Tricky / Edge Case Candidate Transcript

Scenario:
- Candidate mistypes the focus area
- Candidate corrects themselves
- Candidate gives partial answers and pushes back on one assumption
- One LLM evaluator call returns invalid JSON, triggering local fallback

## Transcript

**Candidate setup**

```text
Target role: data analyst
Background: 8.38 CGPA recent graduate with bachelors in AI and data science
Focus area: behaviorial
Please enter one of: behavioral, technical, case, mixed
Focus area: behavioral
```

**Interviewer:** Can you describe a situation where you had to analyze a complex dataset to uncover insights that influenced a decision or strategy?

**Candidate:** I cannot recall, sorry.

**Evaluator:** weak

**Interviewer:** Can you tell me about a time when you had to collaborate with a team that had conflicting priorities?

**Candidate:** I did not encounter such an experience.

**Evaluator:** weak, local fallback used after invalid JSON

**Interviewer:** Can you describe a time when you had to explain a complex data finding to someone without a technical background?

**Candidate:** During my internship at Wolters Kluwer, I worked on a dashboard showing service request metrics like completed requests, pending requests, ownership, and resolution timelines. Some stakeholders were not technical, so instead of explaining the raw data structure, I focused on the business meaning. I used simple visuals, highlighted trends, and explained which teams had higher pending workload and where delays were happening.

**Evaluator:** strong

**Interviewer:** Can you share an example of a time when you had to manage conflicting deadlines or priorities from multiple stakeholders?

**Candidate:** During my internship at Wolters Kluwer, I had to manage requests from different stakeholders while working on dashboards and reporting tasks. One stakeholder needed updates on service request metrics, while another needed revenue-related dashboard work. I clarified deadlines and business impact, prioritized the urgent reporting work, and kept the other stakeholder updated.

**Evaluator:** strong

**Interviewer:** Can you elaborate on the specific metrics you used to assess the business impact of each task?

**Candidate:** I do not remember the exact metrics.

**Evaluator:** weak

**Interviewer:** What would you practice to answer this better next time?

**Candidate:** I would prepare the metrics from my internship dashboards, such as pending requests, completion rate, revenue gaps, and stakeholder deadlines.

**Evaluator:** okay

## Coach Summary

This case shows messy real-world behavior: typo handling, partial answers, LLM formatting fallback, and mixed performance. The candidate has useful experience but needs better recall of metrics, outcomes, and tradeoffs.
