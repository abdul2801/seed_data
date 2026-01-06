from src.utils.id_gen import generate_uuid
from src.utils.time_gen import random_date, business_day_offset
from src.utils.llm_stub import llm
from datetime import datetime, timedelta
import random

def generate_tasks(conn, workspace_id, project_ids, users_by_team, tag_ids, custom_fields):
    """Generates tasks for projects."""
    
    # Get project details to know sections and type
    projects = conn.execute("SELECT project_id, team_id, name, created_at FROM projects WHERE workspace_id = ?", (workspace_id,)).fetchall()
    
    for project in projects:
        project_id = project['project_id']
        team_id = project['team_id']
        project_name = project['name']
        project_created_at = datetime.fromisoformat(str(project['created_at']))
        
        # Get sections
        sections = conn.execute("SELECT section_id, name FROM sections WHERE project_id = ? ORDER BY \"order\"", (project_id,)).fetchall()
        if not sections:
            continue
            
        # Determine project type for LLM
        project_type = "General"
        if "Roadmap" in project_name or "Bug" in project_name:
            project_type = "Engineering"
        elif "Marketing" in project_name or "Launch" in project_name:
            project_type = "Marketing"
            
        # Generate tasks
        num_tasks = random.randint(10, 30)
        for _ in range(num_tasks):
            task_id = generate_uuid()
            
            # 80% chance to be in a section, 20% in first section (Backlog/Inbox)
            section = random.choice(sections)
            section_id = section['section_id']
            
            name = llm.generate_task_name(project_type)
            description = llm.generate_task_description(name)
            
            # Assignee
            assignee_id = random.choice(users_by_team.get(team_id, [None]))
            
            # Dates & Status
            created_at = random_date(project_created_at, datetime.now())
            
            # Due Date Distribution
            # 10% No due date
            # 25% within 1 week
            # 40% within 1 month
            # 20% 1-3 months
            # 5% Overdue (simulated by picking a date in the past relative to now, if not completed)
            
            r = random.random()
            if r < 0.10:
                due_date = None
            elif r < 0.35: # 25%
                days = random.randint(1, 7)
                due_date = business_day_offset(created_at, days)
            elif r < 0.75: # 40%
                days = random.randint(8, 30)
                due_date = business_day_offset(created_at, days)
            elif r < 0.95: # 20%
                days = random.randint(31, 90)
                due_date = business_day_offset(created_at, days)
            else: # 5% - intended to be overdue or long range. 
                # To force "overdue", we need due_date < now. 
                # If created_at is recent, this might be hard, but let's just pick a date close to created_at.
                days = random.randint(1, 5)
                due_date = business_day_offset(created_at, days)

            # Completion Rate
            completion_rate = 0.5
            if project_type == "Engineering":
                completion_rate = 0.75 # Sprint/Bugs
            elif project_type == "Marketing":
                completion_rate = 0.6
            
            completed = random.random() < completion_rate
            completed_at = None
            
            if completed:
                # Completed 1-14 days after creation
                days_to_complete = int(random.lognormvariate(1.5, 0.5)) # Log-normal-ish
                days_to_complete = max(1, min(days_to_complete, 14))
                completed_at = created_at + timedelta(days=days_to_complete)
                if completed_at > datetime.now():
                    completed_at = datetime.now()
                
                # If completed, it's not "overdue" in the active sense, but the due date remains.
            
            due_date_val = due_date.date() if due_date else None

            conn.execute(
                "INSERT INTO tasks (task_id, workspace_id, project_id, section_id, assignee_id, name, description, due_date, completed, completed_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (task_id, workspace_id, project_id, section_id, assignee_id, name, description, due_date_val, completed, completed_at, created_at, created_at)
            )
            
            # Assign Tags
            if tag_ids and random.random() < 0.3:
                num_tags = random.randint(1, 3)
                chosen_tags = random.sample(tag_ids, num_tags)
                for tag_id in chosen_tags:
                    conn.execute(
                        "INSERT INTO task_tags (task_id, tag_id, created_at) VALUES (?, ?, ?)",
                        (task_id, tag_id, created_at)
                    )

            # Assign Custom Fields
            # Priority
            if random.random() < 0.7:
                priority_opt = random.choice(custom_fields["priority"]["options"])
                conn.execute(
                    "INSERT INTO custom_field_values (task_id, custom_field_id, value_enum_option_id) VALUES (?, ?, ?)",
                    (task_id, custom_fields["priority"]["id"], priority_opt)
                )
            
            # Effort
            if random.random() < 0.4:
                effort = random.choice([1, 2, 4, 8, 16])
                conn.execute(
                    "INSERT INTO custom_field_values (task_id, custom_field_id, value_number) VALUES (?, ?, ?)",
                    (task_id, custom_fields["effort"]["id"], effort)
                )

            # Generate Stories (Comments)
            if random.random() < 0.5:
                num_stories = random.randint(1, 5)
                for _ in range(num_stories):
                    story_id = generate_uuid()
                    commenter_id = random.choice(users_by_team.get(team_id, [None]))
                    if commenter_id:
                        text = llm.generate_comment()
                        story_created_at = random_date(created_at, completed_at if completed_at else datetime.now())
                        
                        conn.execute(
                            "INSERT INTO stories (story_id, task_id, created_by_id, text, type, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                            (story_id, task_id, commenter_id, text, 'comment', story_created_at)
                        )

            # Generate Subtasks
            if random.random() < 0.2:
                num_subtasks = random.randint(1, 3)
                for _ in range(num_subtasks):
                    subtask_id = generate_uuid()
                    sub_name = f"Subtask: {llm.generate_task_name(project_type)}"
                    conn.execute(
                        "INSERT INTO tasks (task_id, workspace_id, project_id, parent_id, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (subtask_id, workspace_id, project_id, task_id, sub_name, created_at, created_at)
                    )

