-- Healthcare Database Schema
-- Defines tables for patient demographics and vital measurements

-- Patient demographics table
CREATE TABLE patient (
    patient_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    birth_date DATE NOT NULL
);

-- Vital measurements table (weight and height)
CREATE TABLE vital (
    vital_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    weight DECIMAL(5, 2) NOT NULL COMMENT 'Weight in kg',
    height DECIMAL(5, 2) NOT NULL COMMENT 'Height in cm',
    recorded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE
);

-- Lung function measurements table
CREATE TABLE lung_function (
    lung_function_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    fev1 DECIMAL(6, 2) NOT NULL COMMENT 'Forced Expiratory Volume in 1 second (L)',
    fvc DECIMAL(6, 2) NOT NULL COMMENT 'Forced Vital Capacity (L)',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);


-- Blood pressure measurements table
CREATE TABLE blood_pressure (
    blood_pressure_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    measured_date DATETIME NOT NULL,
    systolic INT NOT NULL COMMENT 'Systolic pressure in mmHg',
    diastolic INT NOT NULL COMMENT 'Diastolic pressure in mmHg',
    pulse INT NOT NULL COMMENT 'Heart rate in bpm',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE,
    INDEX idx_patient_date (patient_id, measured_date)
);

-- Smoking status table
CREATE TABLE smoking (
    smoking_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL UNIQUE,
    status VARCHAR(50) NOT NULL COMMENT 'Current smoking status: current_smoker, former_smoker, never_smoker',
    quit_date DATE COMMENT 'Date patient quit smoking (NULL if never smoked or still smoking)',
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id) ON DELETE CASCADE
);
