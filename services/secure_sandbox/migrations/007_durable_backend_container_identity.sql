-- AXIS durable Docker execution identity extension v0.1.0
-- Apply after 006_execution_controller.sql. Review grants and role ownership.
ALTER TABLE axis_sandbox_backend_executions
  ADD COLUMN IF NOT EXISTS container_id varchar(256);
CREATE UNIQUE INDEX IF NOT EXISTS axis_sandbox_backend_container_uq
  ON axis_sandbox_backend_executions (container_id)
  WHERE container_id IS NOT NULL;
