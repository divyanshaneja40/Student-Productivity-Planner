-- ═══════════════════════════════════════════════════════════
--  Student Productivity Planner — MySQL Setup Script
--  Run once to initialise your database
-- ═══════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS student_planner
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE student_planner;

-- ── USERS ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)  NOT NULL,
    email       VARCHAR(150)  NOT NULL UNIQUE,
    password    VARCHAR(256)  NOT NULL,
    institution VARCHAR(150)  DEFAULT '',
    course      VARCHAR(150)  DEFAULT '',
    year        VARCHAR(20)   DEFAULT '',
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── SUBJECTS ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS subjects (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT          NOT NULL,
    subject_name VARCHAR(100) NOT NULL,
    color        VARCHAR(20)  NOT NULL DEFAULT '#6366f1',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── TASKS ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tasks (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL,
    title       VARCHAR(200) NOT NULL,
    description TEXT,
    priority    VARCHAR(20)  NOT NULL DEFAULT 'medium',   -- low | medium | high
    due_date    DATE                  DEFAULT NULL,
    status      VARCHAR(20)  NOT NULL DEFAULT 'pending',  -- pending | completed
    category    VARCHAR(50)  NOT NULL DEFAULT 'general',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── STUDY PLANS ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS study_plans (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL,
    subject_id  INT          NOT NULL,
    study_date  DATE         NOT NULL,
    study_hours FLOAT        NOT NULL DEFAULT 1.0,
    notes       TEXT,
    completed   TINYINT(1)   NOT NULL DEFAULT 0,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── NOTES ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS notes (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    subject_id INT                   DEFAULT NULL,
    title      VARCHAR(200) NOT NULL,
    content    TEXT,
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── GOALS ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS goals (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL,
    goal_title  VARCHAR(200) NOT NULL,
    goal_type   VARCHAR(20)  NOT NULL DEFAULT 'daily',       -- daily | weekly | monthly
    status      VARCHAR(20)  NOT NULL DEFAULT 'in_progress', -- in_progress | completed
    target_date DATE                  DEFAULT NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── INDEXES (performance) ────────────────────────────────
CREATE INDEX idx_tasks_user_status  ON tasks(user_id, status);
CREATE INDEX idx_tasks_due          ON tasks(due_date);
CREATE INDEX idx_study_plans_date   ON study_plans(user_id, study_date);
CREATE INDEX idx_goals_user_type    ON goals(user_id, goal_type);
CREATE INDEX idx_notes_updated      ON notes(user_id, updated_at);

SELECT 'Database setup complete! Tables created successfully.' AS message;
