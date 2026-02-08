-- Add active_events column to parking_listings if it doesn't exist
-- Run with: psql -d spotshare -f scripts/add_active_events_column.sql

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'parking_listings'
          AND column_name = 'active_events'
    ) THEN
        ALTER TABLE parking_listings
        ADD COLUMN active_events JSONB DEFAULT '[]'::jsonb NOT NULL;
        RAISE NOTICE 'Added active_events column to parking_listings';
    ELSE
        RAISE NOTICE 'Column active_events already exists';
    END IF;
END $$;
