-- Healthcare Database Schema (Alternative Structure)
-- Restructured for normalized design with separate measurement types
-- Contains the same core data as schema.sql but with different organization

-- Patient demographics table
CREATE TABLE patient (
    patient_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    birth_date DATE NOT NULL
);

-- Coded values for smoking status
CREATE TABLE smoking_status_code (
    status_code_id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(50) NOT NULL UNIQUE,
    display VARCHAR(100) NOT NULL,
    description TEXT
);

-- Smoking status history (allows tracking changes over time)
CREATE TABLE patient_smoking (
    smoking_history_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    status_code_id INT NOT NULL,
    recorded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quit_date DATE,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (status_code_id) REFERENCES smoking_status_code(status_code_id)
);

-- Measurement types lookup table
CREATE TABLE measurement_type (
    measurement_type_id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    unit VARCHAR(50),
    description TEXT
);

-- Generic measurements table (normalized approach)
CREATE TABLE patient_measurement (
    measurement_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measurement_type_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    value DECIMAL(10, 2) NOT NULL,
    recorded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (measurement_type_id) REFERENCES measurement_type(measurement_type_id),
    INDEX idx_patient_type_date (patient_id, measurement_type_id, measured_date)
);

-- Anthropometric measurements (separated for more granularity)
CREATE TABLE anthropometric (
    anthropometric_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    weight DECIMAL(5, 2) COMMENT 'Weight in kg',
    height DECIMAL(5, 2) COMMENT 'Height in cm',
    bmi DECIMAL(5, 2) COMMENT 'Body Mass Index (calculated)',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);

-- Respiratory function measurements
CREATE TABLE respiratory_function (
    respiratory_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    fev1 DECIMAL(6, 2) COMMENT 'Forced Expiratory Volume in 1 second (L)',
    fvc DECIMAL(6, 2) COMMENT 'Forced Vital Capacity (L)',
    fev1_fvc_ratio DECIMAL(5, 2) COMMENT 'FEV1/FVC ratio (%)',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);

-- Blood pressure measurements (separated from pulse)
CREATE TABLE blood_pressure (
    blood_pressure_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    systolic INT NOT NULL COMMENT 'Systolic pressure in mmHg',
    diastolic INT NOT NULL COMMENT 'Diastolic pressure in mmHg',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);

-- Heart rate/Pulse measurements (separated from blood pressure)
CREATE TABLE heart_rate (
    heart_rate_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    pulse INT NOT NULL COMMENT 'Heart rate in bpm',
    rhythm VARCHAR(50) COMMENT 'Heart rhythm (regular/irregular)',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);

-- Reference ranges for normal values
CREATE TABLE reference_range (
    range_id INT PRIMARY KEY AUTO_INCREMENT,
    measurement_type_id INT NOT NULL,
    age_group VARCHAR(50),
    gender VARCHAR(10),
    lower_bound DECIMAL(10, 2),
    upper_bound DECIMAL(10, 2),
    notes TEXT,
    FOREIGN KEY (measurement_type_id) REFERENCES measurement_type(measurement_type_id)
);

-- Measurement audit/source tracking
CREATE TABLE measurement_audit (
    audit_id INT PRIMARY KEY AUTO_INCREMENT,
    measurement_id INT,
    anthropometric_id INT,
    respiratory_id INT,
    blood_pressure_id INT,
    heart_rate_id INT,
    source_system VARCHAR(100) COMMENT 'System that recorded the measurement',
    recorded_by VARCHAR(255) COMMENT 'User or device that recorded',
    audit_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'verified' COMMENT 'verified, pending_review, flagged'
);
