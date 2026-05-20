-- Schema for Preventable Infectious Diseases Observatory
-- This SQL defines the database structure for the vaccination and infection tracking application

-- Countries table
CREATE TABLE IF NOT EXISTS countries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    region VARCHAR(50),
    economic_status VARCHAR(50),
    population INTEGER
);

-- Vaccination data table
CREATE TABLE IF NOT EXISTS vaccination_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    antigen VARCHAR(50) NOT NULL,
    doses_administered INTEGER,
    target_doses INTEGER,
    vaccination_rate FLOAT,
    FOREIGN KEY (country_id) REFERENCES countries (id)
);

-- Infection data table
CREATE TABLE IF NOT EXISTS infection_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    disease VARCHAR(50) NOT NULL,
    cases INTEGER,
    cases_per_100k FLOAT,
    FOREIGN KEY (country_id) REFERENCES countries (id)
);

-- Personas table (for mission statement)
CREATE TABLE IF NOT EXISTS personas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    target_audience VARCHAR(100)
);

-- Team members table (for mission statement)
CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    student_number VARCHAR(20) NOT NULL,
    role VARCHAR(100)
);

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_vaccination_country_year ON vaccination_data(country_id, year);
CREATE INDEX IF NOT EXISTS idx_vaccination_antigen ON vaccination_data(antigen);
CREATE INDEX IF NOT EXISTS idx_infection_country_year ON infection_data(country_id, year);
CREATE INDEX IF NOT EXISTS idx_infection_disease ON infection_data(disease);
CREATE INDEX IF NOT EXISTS idx_countries_region ON countries(region);
CREATE INDEX IF NOT EXISTS idx_countries_economic_status ON countries(economic_status);