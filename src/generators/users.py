from faker import Faker
from src.utils.id_gen import generate_uuid
from src.utils.db import get_connection
from datetime import datetime, timedelta
import random

fake = Faker()

def generate_organization(conn):
    """Generates the main organization."""
    org_id = generate_uuid()
    name = fake.company()
    domain = fake.domain_name()
    created_at = datetime.now() - timedelta(days=365*2)
    
    conn.execute(
        "INSERT INTO workspaces (workspace_id, name, domain, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (org_id, name, domain, created_at, created_at)
    )
    return org_id, created_at

def generate_teams(conn, workspace_id, org_created_at, num_users=100):
    """Generates teams for the organization."""
    departments = ["Engineering", "Product", "Marketing", "Sales", "Operations", "HR", "Finance", "Legal"]
    team_ids = []
    
    # Estimate total teams needed (avg 15 users per team)
    total_teams = max(len(departments) * 2, num_users // 15)
    teams_per_dept = total_teams // len(departments)
    
    for dept in departments:
        # Create teams per department
        # Add some variance
        count = random.randint(max(1, teams_per_dept - 2), teams_per_dept + 2)
        for i in range(count):
            team_id = generate_uuid()
            name = f"{dept} - Team {fake.word().capitalize()}"
            created_at = org_created_at + timedelta(days=random.randint(0, 30))
            
            conn.execute(
                "INSERT INTO teams (team_id, workspace_id, name, description, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (team_id, workspace_id, name, f"The {name} team.", created_at, created_at)
            )
            team_ids.append(team_id)
            
    return team_ids

def generate_users(conn, workspace_id, team_ids, num_users=100): # Scaled down default for dev
    """Generates users and assigns them to teams."""
    user_ids = []
    
    # Batch insert for performance
    users_data = []
    memberships_data = []
    
    existing_emails = set()
    
    for _ in range(num_users):
        user_id = generate_uuid()
        name = fake.name()
        
        # Ensure unique email
        base_email = f"{name.replace(' ', '.').lower()}@{fake.domain_name()}"
        email = base_email
        counter = 1
        while email in existing_emails:
            email = f"{name.replace(' ', '.').lower()}{counter}@{fake.domain_name()}"
            counter += 1
        existing_emails.add(email)
        
        created_at = datetime.now() - timedelta(days=random.randint(0, 365))
        
        users_data.append((user_id, workspace_id, email, name, 'member', fake.job(), created_at, created_at))
        user_ids.append(user_id)
        
        # Assign to 1-3 teams
        num_teams = random.randint(1, 3)
        user_teams = random.sample(team_ids, num_teams)
        for team_id in user_teams:
            memberships_data.append((team_id, user_id, 'member', created_at))

    conn.executemany(
        "INSERT INTO users (user_id, workspace_id, email, name, role, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        users_data
    )
    
    conn.executemany(
        "INSERT INTO team_memberships (team_id, user_id, role, joined_at) VALUES (?, ?, ?, ?)",
        memberships_data
    )
    
    return user_ids
