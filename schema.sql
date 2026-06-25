-- Schema for University Presence Application

-- Drop tables if they exist
DROP TABLE IF EXISTS leave_requests CASCADE;
DROP TABLE IF EXISTS attendances CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
DROP TABLE IF EXISTS classes CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Create Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('dosen', 'mahasiswa', 'admin')),
    nim_nip VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Create Classes table
CREATE TABLE classes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    lecturer_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    code VARCHAR(20) UNIQUE NOT NULL
);

-- Create Sessions table
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    class_id INTEGER REFERENCES classes(id) ON DELETE CASCADE,
    otp_code VARCHAR(6) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'expired'))
);

-- Create Attendances table
CREATE TABLE attendances (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
    student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    checkin_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'present' CHECK (status IN ('present', 'sick', 'permit', 'absent')),
    notes TEXT,
    CONSTRAINT unique_session_student UNIQUE (session_id, student_id)
);

-- Create Leave Requests table
CREATE TABLE leave_requests (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    class_id INTEGER REFERENCES classes(id) ON DELETE CASCADE,
    request_date DATE DEFAULT CURRENT_DATE,
    type VARCHAR(10) NOT NULL CHECK (type IN ('sick', 'permit')),
    reason TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    handled_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    handled_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Data (Password is 'password123')
-- Bcrypt Hash: $2b$12$yY4GTVY7AyJrZwo0k0xOT./U67Nvp5HoMjiGGDFumTCAgMyBOPmyu
INSERT INTO users (username, password_hash, full_name, email, role, nim_nip) VALUES
('admin', '$2b$12$yY4GTVY7AyJrZwo0k0xOT./U67Nvp5HoMjiGGDFumTCAgMyBOPmyu', 'Admin Aplikasi', 'admin@univ.ac.id', 'admin', 'admin');

-- Seed Classes
INSERT INTO classes (name, lecturer_id, code) VALUES
('Desktop Programming', NULL, 'DP-2026'),
('Database Systems', NULL, 'DB-2026');
