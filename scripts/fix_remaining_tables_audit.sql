-- Fix: clients, practice_areas, template_library
-- Migrate created_by/updated_by/tenant_id from UUID to VARCHAR(255)
-- and add missing deleted_at / deleted_by audit columns.

BEGIN;

-- ============================================================
-- Helper: get current column state for these 3 tables
-- ============================================================
-- (run first to confirm what exists)
-- SELECT table_name, column_name, data_type
-- FROM information_schema.columns
-- WHERE table_schema='draft'
--   AND table_name IN ('clients','practice_areas','template_library')
--   AND column_name IN ('tenant_id','created_by','updated_by','deleted_at','deleted_by','updated_at')
-- ORDER BY table_name, column_name;

-- ============================================================
-- draft.clients
-- ============================================================

ALTER TABLE draft.clients
    ALTER COLUMN created_by TYPE VARCHAR(255) USING created_by::TEXT;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='clients' AND column_name='updated_by'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.clients
            ALTER COLUMN updated_by TYPE VARCHAR(255) USING updated_by::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='clients' AND column_name='tenant_id'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.clients
            ALTER COLUMN tenant_id TYPE VARCHAR(255) USING tenant_id::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='clients' AND column_name='deleted_at'
    ) THEN
        ALTER TABLE draft.clients ADD COLUMN deleted_at TIMESTAMPTZ NULL;
    END IF;
END$$;

CREATE INDEX IF NOT EXISTS idx_clients_deleted_at
    ON draft.clients (deleted_at)
    WHERE deleted_at IS NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='clients' AND column_name='deleted_by'
    ) THEN
        ALTER TABLE draft.clients ADD COLUMN deleted_by VARCHAR(255) NULL;
    END IF;
END$$;


-- ============================================================
-- draft.practice_areas
-- ============================================================

ALTER TABLE draft.practice_areas
    ALTER COLUMN created_by TYPE VARCHAR(255) USING created_by::TEXT;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='practice_areas' AND column_name='updated_by'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.practice_areas
            ALTER COLUMN updated_by TYPE VARCHAR(255) USING updated_by::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='practice_areas' AND column_name='tenant_id'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.practice_areas
            ALTER COLUMN tenant_id TYPE VARCHAR(255) USING tenant_id::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='practice_areas' AND column_name='deleted_at'
    ) THEN
        ALTER TABLE draft.practice_areas ADD COLUMN deleted_at TIMESTAMPTZ NULL;
    END IF;
END$$;

CREATE INDEX IF NOT EXISTS idx_practice_areas_deleted_at
    ON draft.practice_areas (deleted_at)
    WHERE deleted_at IS NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='practice_areas' AND column_name='deleted_by'
    ) THEN
        ALTER TABLE draft.practice_areas ADD COLUMN deleted_by VARCHAR(255) NULL;
    END IF;
END$$;


-- ============================================================
-- draft.template_library
-- ============================================================

ALTER TABLE draft.template_library
    ALTER COLUMN created_by TYPE VARCHAR(255) USING created_by::TEXT;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='template_library' AND column_name='updated_by'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.template_library
            ALTER COLUMN updated_by TYPE VARCHAR(255) USING updated_by::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='template_library' AND column_name='tenant_id'
          AND data_type='uuid'
    ) THEN
        ALTER TABLE draft.template_library
            ALTER COLUMN tenant_id TYPE VARCHAR(255) USING tenant_id::TEXT;
    END IF;
END$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='template_library' AND column_name='deleted_at'
    ) THEN
        ALTER TABLE draft.template_library ADD COLUMN deleted_at TIMESTAMPTZ NULL;
    END IF;
END$$;

CREATE INDEX IF NOT EXISTS idx_template_library_deleted_at
    ON draft.template_library (deleted_at)
    WHERE deleted_at IS NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='draft' AND table_name='template_library' AND column_name='deleted_by'
    ) THEN
        ALTER TABLE draft.template_library ADD COLUMN deleted_by VARCHAR(255) NULL;
    END IF;
END$$;


-- ============================================================
-- Final verification: no UUID remaining for audit columns
-- ============================================================
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'draft'
  AND column_name  IN ('tenant_id','created_by','updated_by')
  AND data_type    = 'uuid'
ORDER BY table_name, column_name;

COMMIT;
