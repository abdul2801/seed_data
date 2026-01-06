-- Asana Simulation Schema

-- Organizations / Workspaces
CREATE TABLE workspaces (
    workspace_id TEXT PRIMARY KEY, -- UUID
    name TEXT NOT NULL,
    domain TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

-- Teams
CREATE TABLE teams (
    team_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id)
);

-- Users
CREATE TABLE users (
    user_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    role TEXT, -- e.g., 'admin', 'member', 'guest'
    title TEXT, -- Job title
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id)
);

-- Team Memberships
CREATE TABLE team_memberships (
    team_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    role TEXT DEFAULT 'member',
    joined_at TIMESTAMP NOT NULL,
    PRIMARY KEY (team_id, user_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Projects
CREATE TABLE projects (
    project_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    team_id TEXT, -- Projects can be team-less (private to user), but usually belong to a team
    owner_id TEXT,
    name TEXT NOT NULL,
    description TEXT,
    color TEXT,
    status TEXT, -- 'green', 'yellow', 'red', 'on_hold', 'complete'
    due_date DATE,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    archived BOOLEAN DEFAULT 0,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (owner_id) REFERENCES users(user_id)
);

-- Sections
CREATE TABLE sections (
    section_id TEXT PRIMARY KEY, -- UUID
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    "order" INTEGER NOT NULL, -- Display order
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

-- Tasks
CREATE TABLE tasks (
    task_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    project_id TEXT, -- Tasks can belong to multiple projects in real Asana, but simplified here to one main project or NULL (if just in 'My Tasks')
    section_id TEXT,
    assignee_id TEXT,
    parent_id TEXT, -- For subtasks
    name TEXT NOT NULL,
    description TEXT,
    due_date DATE,
    completed BOOLEAN DEFAULT 0,
    completed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id),
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (section_id) REFERENCES sections(section_id),
    FOREIGN KEY (assignee_id) REFERENCES users(user_id),
    FOREIGN KEY (parent_id) REFERENCES tasks(task_id)
);

-- Stories (Comments and Activity)
CREATE TABLE stories (
    story_id TEXT PRIMARY KEY, -- UUID
    task_id TEXT NOT NULL,
    created_by_id TEXT NOT NULL,
    text TEXT, -- Content of the comment or system message
    type TEXT NOT NULL, -- 'comment', 'system'
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (created_by_id) REFERENCES users(user_id)
);

-- Custom Field Definitions
CREATE TABLE custom_field_definitions (
    custom_field_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL, -- 'text', 'enum', 'number', 'date'
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id)
);

-- Custom Field Options (for enum type)
CREATE TABLE custom_field_options (
    option_id TEXT PRIMARY KEY, -- UUID
    custom_field_id TEXT NOT NULL,
    name TEXT NOT NULL,
    color TEXT,
    "order" INTEGER NOT NULL,
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id)
);

-- Project Custom Fields (Association)
CREATE TABLE project_custom_fields (
    project_id TEXT NOT NULL,
    custom_field_id TEXT NOT NULL,
    "order" INTEGER NOT NULL,
    PRIMARY KEY (project_id, custom_field_id),
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id)
);

-- Custom Field Values (on Tasks)
CREATE TABLE custom_field_values (
    task_id TEXT NOT NULL,
    custom_field_id TEXT NOT NULL,
    value_text TEXT,
    value_number REAL,
    value_enum_option_id TEXT,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (custom_field_id) REFERENCES custom_field_definitions(custom_field_id),
    FOREIGN KEY (value_enum_option_id) REFERENCES custom_field_options(option_id)
);

-- Tags
CREATE TABLE tags (
    tag_id TEXT PRIMARY KEY, -- UUID
    workspace_id TEXT NOT NULL,
    name TEXT NOT NULL,
    color TEXT,
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(workspace_id)
);

-- Task Tags
CREATE TABLE task_tags (
    task_id TEXT NOT NULL,
    tag_id TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    PRIMARY KEY (task_id, tag_id),
    FOREIGN KEY (task_id) REFERENCES tasks(task_id),
    FOREIGN KEY (tag_id) REFERENCES tags(tag_id)
);
