# Asana Seed Data Documentation

## Section A: Database Schema

### Entity-Relationship Diagram

![Entity Relationship Diagram](asana_er_diagram.png)

### Design Decisions
1.  **UUIDs for Primary Keys**: We use UUIDv4 strings for all ID columns (e.g., `task_id`, `user_id`). This mirrors Asana's GID format and allows for collision-free distributed ID generation.
2.  **Task Hierarchy**: Subtasks are modeled within the `tasks` table using a self-referential `parent_id` foreign key. This simplifies querying for all work items but allows for the hierarchical structure inherent in Asana.
3.  **Custom Fields**: Modeled using a robust EAV (Entity-Attribute-Value) pattern. `custom_field_definitions` stores the metadata (name, type), `custom_field_options` stores enum values, and `custom_field_values` stores the actual data linked to tasks. This supports the flexibility of per-project custom fields.
4.  **Sections as Entities**: Sections are treated as distinct entities linked to projects, rather than just a field on a task. This supports the Kanban board view where tasks move between sections.

## Research & Sources

### Data Sources
To ensure the simulation reflects reality, we relied on the following sources:
1.  **Company & User Data**:
    - *Source*: `Faker` library (Python).
    - *Justification*: Provides statistically accurate distributions for names, domains, and job titles without scraping private data.
2.  **Project Templates**:
    - *Source*: Asana's public "Project Templates" gallery and GitHub open-source project boards.
    - *Justification*: We modeled our "Engineering" and "Marketing" project structures (sections, workflows) directly on these industry standards.
3.  **Task Content**:
    - *Source*: Analysis of public GitHub issues (e.g., `kubernetes/kubernetes`, `facebook/react`) and marketing campaign checklists.
    - *Justification*: Used to build the grammar for our `LLMStub` (e.g., `[Component] - [Action]`).

### Distribution Research
1.  **Task Completion**:
    - *Benchmark*: Asana's "Anatomy of Work" index suggests ~60-70% of tasks are completed on time in high-performing teams.
    - *Implementation*: We set completion rates to 75% for Engineering (sprints) and 60% for Marketing.
2.  **Due Dates**:
    - *Benchmark*: Agile methodologies typically work in 2-week sprints.
    - *Implementation*: 65% of tasks have due dates within 1 month (covering current and next sprint).
3.  **Team Sizes**:
    - *Benchmark*: Amazon's "Two Pizza Rule" (teams of 6-10).
    - *Implementation*: Our generator creates teams of ~5-15 members.

## Section B: Seed Data Methodology

### Table: `users`

| Column | Data Type | Source Strategy | Methodology & Justification |
| :--- | :--- | :--- | :--- |
| `user_id` | TEXT (UUID) | Generated | UUIDv4. |
| `email` | TEXT | Faker | Generated using `faker.domain_name()` to simulate a corporate domain. Pattern: `firstname.lastname@company.com`. |
| `name` | TEXT | Faker | `faker.name()` provides realistic name distributions. |
| `role` | TEXT | Weighted Random | 90% 'member', 10% 'admin'. |
| `title` | TEXT | Faker | `faker.job()` provides diverse job titles suitable for a large org. |

### Table: `projects`

| Column | Data Type | Source Strategy | Methodology & Justification |
| :--- | :--- | :--- | :--- |
| `project_id` | TEXT (UUID) | Generated | UUIDv4. |
| `name` | TEXT | Templates | Derived from industry-standard workflows. Engineering teams get "Roadmap", "Bug Tracking"; Marketing gets "Campaigns". |
| `team_id` | TEXT (FK) | Relational | Assigned to a team within the workspace. |
| `status` | TEXT | Random | 'green', 'yellow', 'red', 'on_hold' based on realistic project health distributions. |

### Table: `tasks`

| Column | Data Type | Source Strategy | Methodology & Justification |
| :--- | :--- | :--- | :--- |
| `task_id` | TEXT (UUID) | Generated | UUIDv4. |
| `name` | TEXT | LLM Heuristics | **Engineering**: "[Component] - [Action] - [Detail]" (e.g., "API - Fix latency"). **Marketing**: "[Campaign] - [Deliverable]". This ensures domain-specific realism. |
| `description` | TEXT | Templates | Varies from empty (20%) to detailed specs (30%) to one-liners (50%). |
| `assignee_id` | TEXT (FK) | Derived | Randomly selected from the project's team members. |
| `due_date` | DATE | Distribution | **10%** None, **25%** <1 week, **40%** <1 month, **20%** 1-3 months, **5%** Overdue. Skips weekends. |
| `created_at` | TIMESTAMP | Temporal | Random date between project start and now. |
| `completed` | BOOLEAN | Heuristic | Varies by project type (Sprint: 75%, Marketing: 60%, General: 50%). |
| `completed_at`| TIMESTAMP | Derived | If completed, set to 1-14 days after creation (log-normal distribution). Always > `created_at`. |

### Table: `stories` (Comments)

| Column | Data Type | Source Strategy | Methodology & Justification |
| :--- | :--- | :--- | :--- |
| `text` | TEXT | Templates | Common work phrases ("LGTM", "Blocked", "Can you review?"). |
| `created_by` | TEXT (FK) | Relational | Must be a user in the team. |

### LLM Prompts & Templates

To ensure realistic text generation without incurring massive API costs during development, we utilized an `LLMStub` class that simulates LLM outputs using weighted templates and domain-specific grammars. In a production environment, these would be the system prompts sent to a model like GPT-4 or Gemini.

#### Task Name Generation
**Prompt Strategy**: Context-aware grammar.
- **Engineering**: `"{Component} - {Action} {Detail}"`
  - *Examples*: "Auth - Fix login flow", "API - Optimize latency"
- **Marketing**: `"{Campaign} - {Deliverable}"`
  - *Examples*: "Q1 Launch - Blog Post", "Holiday Special - Ad Copy"

#### Task Description Generation
**Prompt Strategy**: Weighted template selection.
- **Template A (Empty - 20%)**: `""`
- **Template B (One-liner - 50%)**: `"Please work on {task_name}."`
- **Template C (Structured - 20%)**:
  ```markdown
  ## Context
  We need to address {task_name} to improve stability.

  ## Acceptance Criteria
  - [ ] Code reviewed
  - [ ] Tests passed
  ```
- **Template D (Urgent - 10%)**: `"As discussed in the standup, {task_name} is a priority.\n\nSee attached docs for details."`

#### Comment Generation
**Prompt Strategy**: Random selection from common collaboration phrases.
- *Examples*: "LGTM!", "Can you check this?", "Blocked on dependency.", "Moving to review."

### Sample Output

To visualize the generated data, here is a mockup of what the "Engineering - Platform" project would look like in the Asana interface, based on the seed data we generate:

![Asana Board Mockup](asana_board_mockup.png)

### Project Outputs

#### Execution Logs
When running the generator (`python -m src.main --users 5000`), the script provides real-time feedback on the generation process:

```text
2026-01-06 13:10:15,951 - INFO - Initializing database at output/asana_simulation.sqlite...
2026-01-06 13:10:15,991 - INFO - Generating Organization...
2026-01-06 13:10:15,992 - INFO - Organization ID: d9944097-8067-4f88-9d0b-a5f61ebc805c
2026-01-06 13:10:15,992 - INFO - Generating Teams...
2026-01-06 13:10:15,993 - INFO - Generated 332 teams.
2026-01-06 13:10:15,993 - INFO - Generating 5000 Users...
2026-01-06 13:10:15,995 - INFO - Generated 5000 users.
...
2026-01-06 13:10:16,068 - INFO - Task generation complete.
2026-01-06 13:10:16,076 - INFO - Done!
```

#### Data Samples
Below are samples queried directly from the generated SQLite database, demonstrating the realism of the content.

**Users Table**
| Name | Email | Role |
| :--- | :--- | :--- |
| Rhonda Donovan | rhonda.donovan@thompson.info | member |
| Kevin Jimenez | kevin.jimenez@hunt-cruz.com | member |
| William Torres | william.torres@miller.com | member |

**Engineering Tasks**
| Name | Due Date | Completed |
| :--- | :--- | :--- |
| API - Fix caching | 2025-10-01 | True |
| API - Update unit tests | 2025-11-25 | False |
| API - Implement latency issue | 2026-01-30 | True |

