-- Fix: validation_rules.updated_by was UUID (pre-existing column) — migrate to VARCHAR(255)
-- The audit_standardization_20260302.sql migration skipped it because the column already existed.

ALTER TABLE draft.validation_rules
    ALTER COLUMN updated_by TYPE VARCHAR(255) USING updated_by::TEXT;

COMMENT ON COLUMN draft.validation_rules.updated_by IS 'Clerk user/org ID of last editor — VARCHAR(255), never a UUID.';

-- Verify
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_schema = 'draft'
  AND table_name   = 'validation_rules'
  AND column_name  = 'updated_by';
