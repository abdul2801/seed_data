from src.utils.id_gen import generate_uuid
from src.utils.time_gen import random_date
import random
from datetime import datetime, timedelta

PROJECT_TEMPLATES = {
    "Engineering": [
        {"name": "Q1 Roadmap", "sections": ["Backlog", "To Do", "In Progress", "Review", "Done"]},
        {"name": "Bug Tracking", "sections": ["Triage", "High Priority", "Low Priority", "Resolved"]},
        {"name": "Infrastructure Migration", "sections": ["Planning", "Execution", "Validation", "Rollout"]},
    ],
    "Marketing": [
        {"name": "Social Media Calendar", "sections": ["Ideas", "Drafting", "Scheduled", "Published"]},
        {"name": "Product Launch", "sections": ["Strategy", "Assets", "Outreach", "Launch Day"]},
    ],
    "Product": [
        {"name": "User Research", "sections": ["Recruiting", "Interviews", "Analysis", "Insights"]},
        {"name": "Feature Specs", "sections": ["Draft", "Review", "Approved", "Handed Off"]},
    ],
    "Sales": [
        {"name": "Lead Pipeline", "sections": ["New Leads", "Contacted", "Qualified", "Proposal", "Closed"]},
    ],
    "Operations": [
        {"name": "Office Move", "sections": ["Planning", "Logistics", "IT Setup", "Move Day"]},
    ]
}

def generate_projects(conn, workspace_id, team_ids, users_by_team):
    """Generates projects for teams."""
    project_ids = []
    
    # Get team details to know department
    teams = conn.execute("SELECT team_id, name FROM teams WHERE workspace_id = ?", (workspace_id,)).fetchall()
    
    for team in teams:
        team_id = team['team_id']
        team_name = team['name']
        
        # Determine department from name
        dept = "Engineering" # Default
        for key in PROJECT_TEMPLATES.keys():
            if key in team_name:
                dept = key
                break
        
        # Generate 2-5 projects per team
        num_projects = random.randint(2, 5)
        for _ in range(num_projects):
            template = random.choice(PROJECT_TEMPLATES.get(dept, PROJECT_TEMPLATES["Engineering"]))
            
            project_id = generate_uuid()
            name = template["name"]
            
            # Pick an owner from the team
            owner_id = random.choice(users_by_team.get(team_id, [None]))
            
            created_at = random_date(datetime.now() - timedelta(days=180), datetime.now())
            
            conn.execute(
                "INSERT INTO projects (project_id, workspace_id, team_id, owner_id, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (project_id, workspace_id, team_id, owner_id, name, created_at, created_at)
            )
            project_ids.append(project_id)
            
            # Generate sections
            for i, section_name in enumerate(template["sections"]):
                section_id = generate_uuid()
                conn.execute(
                    "INSERT INTO sections (section_id, project_id, name, \"order\", created_at) VALUES (?, ?, ?, ?, ?)",
                    (section_id, project_id, section_name, i, created_at)
                )
                
    return project_ids
