-- ============================================
-- Library Management System - Database Schema
-- Run this entire file in MySQL Workbench
-- ============================================

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- ── BOOKS TABLE ──────────────────────────────
CREATE TABLE IF NOT EXISTS books (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    author      VARCHAR(150) NOT NULL,
    category    VARCHAR(100),
    isbn        VARCHAR(20) UNIQUE,
    quantity    INT DEFAULT 1,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── MEMBERS TABLE ────────────────────────────
CREATE TABLE IF NOT EXISTS members (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    phone       VARCHAR(20),
    address     TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── ISSUE TABLE ──────────────────────────────
CREATE TABLE IF NOT EXISTS issued_books (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    member_id   INT NOT NULL,
    book_id     INT NOT NULL,
    issue_date  DATE NOT NULL,
    due_date    DATE NOT NULL,
    returned    TINYINT(1) DEFAULT 0,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (book_id)   REFERENCES books(id)   ON DELETE CASCADE
);

-- ── SAMPLE DATA (optional) ───────────────────
INSERT INTO books (title, author, category, isbn, quantity) VALUES
('Python Crash Course', 'Eric Matthes', 'Programming', '978-1593279288', 3),
('Clean Code', 'Robert C. Martin', 'Programming', '978-0132350884', 2),
('Database Design', 'C.J. Date', 'Database', '978-0321197849', 1);

INSERT INTO members (name, email, phone, address) VALUES
('Ali Khan', 'ali@example.com', '0300-1234567', 'Peshawar, KPK'),
('Sara Ahmed', 'sara@example.com', '0311-9876543', 'Kohat, KPK');
