import random

class LLMStub:
    """
    A stub for LLM generation. 
    In a real scenario, this would call an API (OpenAI, Gemini, etc.).
    Here we use templates and heuristics to simulate LLM output for reproducibility and cost.
    """
    
    def generate_task_name(self, project_type, context=None):
        if project_type == "Engineering":
            components = ["Auth", "API", "Frontend", "Database", "CI/CD", "Search", "Notifications"]
            actions = ["Fix", "Implement", "Refactor", "Optimize", "Update", "Debug"]
            details = ["latency issue", "login flow", "schema migration", "unit tests", "caching", "memory leak"]
            return f"{random.choice(components)} - {random.choice(actions)} {random.choice(details)}"
        elif project_type == "Marketing":
            campaigns = ["Q1 Launch", "Holiday Special", "Rebranding", "Email Drip", "Social Media Push"]
            deliverables = ["Blog Post", "Ad Copy", "Banner Design", "Landing Page", "Video Script"]
            return f"{random.choice(campaigns)} - {random.choice(deliverables)}"
        else:
            verbs = ["Review", "Create", "Update", "Analyze", "Schedule"]
            nouns = ["report", "meeting", "budget", "proposal", "timeline"]
            return f"{random.choice(verbs)} {random.choice(nouns)}"

    def generate_task_description(self, task_name):
        templates = [
            "", # Empty
            f"Please work on {task_name}.",
            f"## Context\nWe need to address {task_name} to improve stability.\n\n## Acceptance Criteria\n- [ ] Code reviewed\n- [ ] Tests passed",
            f"As discussed in the standup, {task_name} is a priority.\n\nSee attached docs for details."
        ]
        weights = [0.2, 0.5, 0.2, 0.1]
        return random.choices(templates, weights=weights, k=1)[0]

    def generate_comment(self):
        comments = [
            "LGTM!",
            "Can you check this?",
            "Blocked on dependency.",
            "Done.",
            "Moving to review.",
            "Please update the PR.",
            "Nice work!",
            "cc @assignee"
        ]
        return random.choice(comments)

llm = LLMStub()
