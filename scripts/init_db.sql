-- Initialize database with any required setup
-- This script runs when the PostgreSQL container starts for the first time

-- Create database if it doesn't exist (handled by POSTGRES_DB environment variable)
-- Additional initialization can be added here

-- Example: Create indexes for better performance
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_status ON tasks(status);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_created_at ON tasks(created_at);

-- Example: Create a view for task statistics
-- CREATE OR REPLACE VIEW task_stats AS
-- SELECT 
--     status,
--     COUNT(*) as count
-- FROM tasks
-- GROUP BY status;
