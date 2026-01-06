# Asana Seed Data Generator

This repository contains a Python-based tool to generate realistic seed data for an Asana-like environment. It simulates a B2B SaaS company with workspaces, teams, projects, tasks, and more.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repo_url>
    cd asana_seed_data
    ```

2.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the main script to generate the database:

```bash
python -m src.main --users 5000
```

Arguments:
- `--db`: Path to the output SQLite database (default: `output/asana_simulation.sqlite`)
- `--users`: Number of users to generate (default: 100). Use 5000-10000 for a full-scale simulation.

## Project Structure

- `schema.sql`: SQLite database schema.
- `src/`: Source code.
    - `generators/`: Data generation logic for different entities.
    - `utils/`: Helper functions (DB, UUID, Date, LLM Stub).
    - `main.py`: Entry point.
- `output/`: Generated artifacts.

## Methodology

The data generation uses a mix of:
- **Faker**: For realistic names, emails, and companies.
- **Templates**: For project structures (e.g., "Engineering" vs "Marketing" workflows).
- **Heuristics**: For task names and descriptions (simulating LLM output) and date distributions.
