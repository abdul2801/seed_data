from src.utils.id_gen import generate_uuid
from src.utils.time_gen import random_date
from datetime import datetime
import random

def generate_tags(conn, workspace_id, org_created_at):
    """Generates tags for the workspace."""
    tags = ["Bug", "Feature", "Enhancement", "Documentation", "Design", "Marketing", "Urgent", "Later", "Q1", "Q2"]
    tag_ids = []
    
    for name in tags:
        tag_id = generate_uuid()
        conn.execute(
            "INSERT INTO tags (tag_id, workspace_id, name, color, created_at) VALUES (?, ?, ?, ?, ?)",
            (tag_id, workspace_id, name, "blue", org_created_at)
        )
        tag_ids.append(tag_id)
    
    return tag_ids

def generate_custom_fields(conn, workspace_id, org_created_at):
    """Generates custom definitions."""
    # Priority (Enum)
    priority_id = generate_uuid()
    conn.execute(
        "INSERT INTO custom_field_definitions (custom_field_id, workspace_id, name, type, description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (priority_id, workspace_id, "Priority", "enum", "Task priority level", org_created_at)
    )
    
    priority_options = [("High", "red"), ("Medium", "yellow"), ("Low", "green")]
    priority_option_ids = []
    for i, (name, color) in enumerate(priority_options):
        opt_id = generate_uuid()
        conn.execute(
            "INSERT INTO custom_field_options (option_id, custom_field_id, name, color, \"order\") VALUES (?, ?, ?, ?, ?)",
            (opt_id, priority_id, name, color, i)
        )
        priority_option_ids.append(opt_id)

    # Effort (Number)
    effort_id = generate_uuid()
    conn.execute(
        "INSERT INTO custom_field_definitions (custom_field_id, workspace_id, name, type, description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (effort_id, workspace_id, "Effort (Hours)", "number", "Estimated hours", org_created_at)
    )

    return {
        "priority": {"id": priority_id, "options": priority_option_ids},
        "effort": {"id": effort_id}
    }
