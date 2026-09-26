-- init.sql
-- This runs automatically on first Postgres startup

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);

-- Insert example tasks only if the table is empty
INSERT INTO tasks (title, done)
SELECT * FROM (VALUES
    ('Learn FastAPI', 0),
    ('Build a CRUD API', 0),
    ('Deploy with Docker', 1)
) AS example(title, done)
WHERE NOT EXISTS (SELECT 1 FROM tasks);
