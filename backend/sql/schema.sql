-- MatchHub PostgreSQL DDL Schema (21 Core Tables)
-- Generated as reference schema matching SQLAlchemy models & Alembic migration.

CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    code VARCHAR(32) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'student', 'company')),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    student_code VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    gender VARCHAR(16) NOT NULL DEFAULT 'male' CHECK (gender IN ('male', 'female', 'other')),
    department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
    gpa DOUBLE PRECISION NOT NULL DEFAULT 3.0 CHECK (gpa >= 0.0 AND gpa <= 4.0),
    skills TEXT,
    phone VARCHAR(30),
    bio TEXT
);

CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    address VARCHAR(500),
    website VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'pending'))
);

CREATE TABLE company_members (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    position VARCHAR(120) NOT NULL DEFAULT 'Recruiter',
    UNIQUE (user_id, company_id)
);

CREATE TABLE internship_cycles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL CHECK (end_date >= start_date),
    deadline TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'open'
        CHECK (status IN ('draft', 'open', 'closed', 'matched', 'published', 'archived')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE internship_positions (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    cycle_id INTEGER NOT NULL REFERENCES internship_cycles(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    requirements TEXT,
    location VARCHAR(255),
    quota INTEGER NOT NULL DEFAULT 1 CHECK (quota > 0),
    status VARCHAR(20) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed', 'filled'))
);

CREATE TABLE student_preferences (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    cycle_id INTEGER NOT NULL REFERENCES internship_cycles(id) ON DELETE CASCADE,
    position_id INTEGER NOT NULL REFERENCES internship_positions(id) ON DELETE CASCADE,
    rank INTEGER NOT NULL CHECK (rank >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, cycle_id, position_id),
    UNIQUE (student_id, cycle_id, rank)
);

CREATE TABLE position_preferences (
    id SERIAL PRIMARY KEY,
    position_id INTEGER NOT NULL REFERENCES internship_positions(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    rank INTEGER NOT NULL CHECK (rank >= 1),
    score DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (position_id, student_id),
    UNIQUE (position_id, rank)
);

CREATE TABLE company_department_quotas (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    cycle_id INTEGER NOT NULL REFERENCES internship_cycles(id) ON DELETE CASCADE,
    department_id INTEGER NOT NULL REFERENCES departments(id) ON DELETE CASCADE,
    min_count INTEGER NOT NULL DEFAULT 0 CHECK (min_count >= 0),
    min_ratio DOUBLE PRECISION NOT NULL DEFAULT 0.0 CHECK (min_ratio >= 0.0 AND min_ratio <= 1.0),
    UNIQUE (company_id, cycle_id, department_id)
);

CREATE TABLE dorm_cycles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL CHECK (end_date >= start_date),
    deadline TIMESTAMPTZ,
    group_policy VARCHAR(40) NOT NULL DEFAULT 'clique_mutual',
    status VARCHAR(20) NOT NULL DEFAULT 'open'
        CHECK (status IN ('draft', 'open', 'closed', 'matched', 'published', 'archived')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE dorm_buildings (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    address VARCHAR(500),
    gender_policy VARCHAR(20) NOT NULL DEFAULT 'mixed'
        CHECK (gender_policy IN ('male', 'female', 'mixed'))
);

CREATE TABLE rooms (
    id SERIAL PRIMARY KEY,
    building_id INTEGER NOT NULL REFERENCES dorm_buildings(id) ON DELETE CASCADE,
    room_number VARCHAR(50) NOT NULL,
    floor INTEGER NOT NULL DEFAULT 1,
    capacity INTEGER NOT NULL CHECK (capacity IN (2, 4, 6)),
    gender_policy VARCHAR(20) NOT NULL DEFAULT 'male'
        CHECK (gender_policy IN ('male', 'female', 'mixed')),
    status VARCHAR(20) NOT NULL DEFAULT 'available'
        CHECK (status IN ('available', 'full', 'maintenance')),
    UNIQUE (building_id, room_number)
);

CREATE TABLE dorm_applications (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    cycle_id INTEGER NOT NULL REFERENCES dorm_cycles(id) ON DELETE CASCADE,
    preferred_capacity INTEGER,
    priority INTEGER NOT NULL DEFAULT 1,
    note TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'submitted'
        CHECK (status IN ('submitted', 'approved', 'rejected', 'assigned', 'waitlisted')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, cycle_id)
);

CREATE TABLE roommate_preferences (
    id SERIAL PRIMARY KEY,
    cycle_id INTEGER NOT NULL REFERENCES dorm_cycles(id) ON DELETE CASCADE,
    requester_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    target_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    rank INTEGER NOT NULL DEFAULT 1 CHECK (rank >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (requester_id <> target_id),
    UNIQUE (cycle_id, requester_id, target_id),
    UNIQUE (cycle_id, requester_id, rank)
);

CREATE TABLE matching_runs (
    id SERIAL PRIMARY KEY,
    internship_cycle_id INTEGER REFERENCES internship_cycles(id) ON DELETE CASCADE,
    dorm_cycle_id INTEGER REFERENCES dorm_cycles(id) ON DELETE CASCADE,
    run_type VARCHAR(20) NOT NULL CHECK (run_type IN ('internship', 'dorm')),
    algorithm VARCHAR(64) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'completed'
        CHECK (status IN ('running', 'completed', 'published', 'failed', 'infeasible')),
    is_published BOOLEAN NOT NULL DEFAULT FALSE,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    runtime_ms DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    metrics JSONB,
    notes TEXT,
    CHECK (
        (internship_cycle_id IS NOT NULL AND dorm_cycle_id IS NULL) OR
        (internship_cycle_id IS NULL AND dorm_cycle_id IS NOT NULL)
    )
);

CREATE TABLE room_assignments (
    id SERIAL PRIMARY KEY,
    cycle_id INTEGER NOT NULL REFERENCES dorm_cycles(id) ON DELETE CASCADE,
    room_id INTEGER NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    matching_run_id INTEGER NOT NULL REFERENCES matching_runs(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL DEFAULT 'assigned'
        CHECK (status IN ('assigned', 'published', 'cancelled')),
    UNIQUE (cycle_id, student_id, matching_run_id)
);

CREATE TABLE internship_matches (
    id SERIAL PRIMARY KEY,
    matching_run_id INTEGER NOT NULL REFERENCES matching_runs(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    position_id INTEGER NOT NULL REFERENCES internship_positions(id) ON DELETE CASCADE,
    student_rank INTEGER,
    position_rank INTEGER,
    total_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    UNIQUE (matching_run_id, student_id)
);

CREATE TABLE blocking_pairs (
    id SERIAL PRIMARY KEY,
    matching_run_id INTEGER NOT NULL REFERENCES matching_runs(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    position_id INTEGER REFERENCES internship_positions(id) ON DELETE CASCADE,
    other_student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
    reason TEXT NOT NULL,
    UNIQUE (matching_run_id, student_id, position_id)
);

CREATE TABLE dorm_matching_results (
    id SERIAL PRIMARY KEY,
    matching_run_id INTEGER NOT NULL REFERENCES matching_runs(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    room_id INTEGER REFERENCES rooms(id) ON DELETE SET NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'assigned',
    reason TEXT,
    UNIQUE (matching_run_id, student_id)
);

CREATE TABLE matching_constraints (
    id SERIAL PRIMARY KEY,
    matching_run_id INTEGER NOT NULL REFERENCES matching_runs(id) ON DELETE CASCADE,
    constraint_type VARCHAR(64) NOT NULL,
    constraint_value JSONB,
    is_hard_constraint BOOLEAN NOT NULL DEFAULT TRUE
);
