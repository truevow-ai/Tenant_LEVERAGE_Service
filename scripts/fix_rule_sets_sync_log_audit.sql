-- Fix: rule_sets and sync_log — extend audit columns to match platform standard
-- Both tables were missed by audit_standardization_20260302.sql

BEGIN;

-- ---------------------------------------------------------------------------
-- draft.rule_sets
-- ---------------------------------------------------------------------------

-- created_by: UUID → VARCHAR(255)
ALTER TABLE draft.rule_sets
    ALTER COLUMN created_by TYPE VARCHAR(255) USING created_by::TEXT;

-- updated_by: UUID → VARCHAR(255)
ALTER TABLE draft.rule_sets
    ALTER COLUMN updated_by TYPE VARCHAR(255) USING updated_by::TEXT;

-- Add deleted_at (indexed)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='rule_sets' AND column_name='deleted_at'
    ) THEN
        ALTER TABLE draft.rule_sets ADD COLUMN deleted_at TIMESTAMPTZ NULL;
    END IF;
END$$;

CREATE INDEX IF NOT EXISTS idx_rule_sets_deleted_at
    ON draft.rule_sets (deleted_at)
    WHERE deleted_at IS NOT NULL;

-- Add deleted_by
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='rule_sets' AND column_name='deleted_by'
    ) THEN
        ALTER TABLE draft.rule_sets ADD COLUMN deleted_by VARCHAR(255) NULL;
    END IF;
END$$;

-- ---------------------------------------------------------------------------
-- draft.sync_log  (append-only operation log — add tenant_id type fix only)
-- ---------------------------------------------------------------------------

-- tenant_id: UUID → VARCHAR(255)
ALTER TABLE draft.sync_log
    ALTER COLUMN tenant_id TYPE VARCHAR(255) USING tenant_id::TEXT;

-- ---------------------------------------------------------------------------
-- Verify
-- ---------------------------------------------------------------------------
SELECT table_name, column_name, data_type, character_maximum_length
FROM information_schema.columns
WHERE table_schema = 'draft'
  AND table_name   IN ('rule_sets', 'sync_log')
  AND column_name  IN ('tenant_id','created_by','updated_by','deleted_at','deleted_by')
ORDER BY table_name, column_name;

COMMIT;
