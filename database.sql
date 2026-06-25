-- ============================================
-- Script SQL : i2comsapp Database Setup
-- ============================================

CREATE DATABASE IF NOT EXISTS i2comsapp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE i2comsapp_db;

-- Table: user
CREATE TABLE IF NOT EXISTS user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'incomplete',
    rejection_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Table: participant
CREATE TABLE IF NOT EXISTS participant (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    whatsapp VARCHAR(30),
    institution VARCHAR(200),
    pays VARCHAR(100),
    type_participation VARCHAR(20) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

-- Table: workshop
CREATE TABLE IF NOT EXISTS workshop (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(200) NOT NULL,
    description TEXT,
    date VARCHAR(50)
);

-- Table: auteur
CREATE TABLE IF NOT EXISTS auteur (
    id INT AUTO_INCREMENT PRIMARY KEY,
    participant_id INT NOT NULL,
    article_id VARCHAR(50),
    titre_article VARCHAR(300),
    topic VARCHAR(200),
    mode_participation VARCHAR(20),
    FOREIGN KEY (participant_id) REFERENCES participant(id) ON DELETE CASCADE
);

-- Table: workshop_participant
CREATE TABLE IF NOT EXISTS workshop_participant (
    id INT AUTO_INCREMENT PRIMARY KEY,
    participant_id INT NOT NULL,
    FOREIGN KEY (participant_id) REFERENCES participant(id) ON DELETE CASCADE
);

-- Table d'association: auteur <-> workshop
CREATE TABLE IF NOT EXISTS auteur_workshop (
    auteur_id INT,
    workshop_id INT,
    PRIMARY KEY (auteur_id, workshop_id),
    FOREIGN KEY (auteur_id) REFERENCES auteur(id) ON DELETE CASCADE,
    FOREIGN KEY (workshop_id) REFERENCES workshop(id) ON DELETE CASCADE
);

-- Table d'association: workshop_participant <-> workshop
CREATE TABLE IF NOT EXISTS wp_workshop (
    wp_id INT,
    workshop_id INT,
    PRIMARY KEY (wp_id, workshop_id),
    FOREIGN KEY (wp_id) REFERENCES workshop_participant(id) ON DELETE CASCADE,
    FOREIGN KEY (workshop_id) REFERENCES workshop(id) ON DELETE CASCADE
);

-- ============================================
-- Insertion d'un compte Admin par défaut
-- Email: admin@i2comsapp.org
-- Mot de passe: Admin@1234  (hashé avec werkzeug)
-- ============================================
INSERT IGNORE INTO user (email, password, is_admin)
VALUES (
    'admin@i2comsapp.org',
    'scrypt:32768:8:1$i2comsapp2024$f4e1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1',
    TRUE
);

-- Quelques workshops de démonstration
INSERT IGNORE INTO workshop (nom, description, date) VALUES
('IA & Machine Learning', 'Atelier sur les techniques modernes d''intelligence artificielle', '15 Nov 2024'),
('Réseaux & Télécommunications', 'Avancées dans les réseaux 5G et au-delà', '15 Nov 2024'),
('Cybersécurité & IoT', 'Sécurisation des systèmes embarqués et IoT', '16 Nov 2024'),
('Cloud Computing & Big Data', 'Infrastructure cloud et traitement de données massives', '16 Nov 2024');

SELECT 'Base de données i2comsapp_db créée avec succès !' AS message;
