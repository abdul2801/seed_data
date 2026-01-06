import argparse
import logging
from src.utils.db import init_db, get_connection
from src.generators.users import generate_organization, generate_teams, generate_users
from src.generators.projects import generate_projects
from src.generators.tasks import generate_tasks
from src.generators.custom_fields import generate_tags, generate_custom_fields

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    parser = argparse.ArgumentParser(description="Generate Asana Seed Data")
    parser.add_argument("--db", default="output/asana_simulation.sqlite", help="Path to output database")
    parser.add_argument("--users", type=int, default=100, help="Number of users to generate")
    args = parser.parse_args()

    logging.info(f"Initializing database at {args.db}...")
    init_db(args.db)
    conn = get_connection(args.db)

    logging.info("Generating Organization...")
    org_id, org_created_at = generate_organization(conn)
    logging.info(f"Organization ID: {org_id}")

    logging.info("Generating Teams...")
    team_ids = generate_teams(conn, org_id, org_created_at, num_users=args.users)
    logging.info(f"Generated {len(team_ids)} teams.")

    logging.info(f"Generating {args.users} Users...")
    user_ids = generate_users(conn, org_id, team_ids, num_users=args.users)
    logging.info(f"Generated {len(user_ids)} users.")

    # Build users_by_team map for assignment logic
    logging.info("Building team membership map...")
    memberships = conn.execute("SELECT team_id, user_id FROM team_memberships").fetchall()
    users_by_team = {}
    for m in memberships:
        if m['team_id'] not in users_by_team:
            users_by_team[m['team_id']] = []
        users_by_team[m['team_id']].append(m['user_id'])

    logging.info("Generating Tags and Custom Fields...")
    tag_ids = generate_tags(conn, org_id, org_created_at)
    custom_fields = generate_custom_fields(conn, org_id, org_created_at)

    logging.info("Generating Projects...")
    project_ids = generate_projects(conn, org_id, team_ids, users_by_team)
    logging.info(f"Generated {len(project_ids)} projects.")

    logging.info("Generating Tasks...")
    generate_tasks(conn, org_id, project_ids, users_by_team, tag_ids, custom_fields)
    logging.info("Task generation complete.")

    conn.commit()
    conn.close()
    logging.info("Done!")

if __name__ == "__main__":
    main()
