-- Initialize Postgres with RLS support
-- This script runs automatically when the database is first created

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Grant all privileges to nexa_user
GRANT ALL PRIVILEGES ON DATABASE nexa_db TO nexa_user;
