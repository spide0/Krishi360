-- Create database
CREATE DATABASE IF NOT EXISTS krishi360 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE krishi360;

-- Users
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('farmer','consultant','trader','admin') NOT NULL DEFAULT 'farmer',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Equipment Rental
CREATE TABLE IF NOT EXISTS equipment_rental (
  id INT AUTO_INCREMENT PRIMARY KEY,
  equipment_name VARCHAR(120) NOT NULL,
  type VARCHAR(80) NOT NULL,
  price_per_day DECIMAL(10,2) NOT NULL,
  availability ENUM('available','booked') NOT NULL DEFAULT 'available',
  owner_id INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Advisory
CREATE TABLE IF NOT EXISTS advisory (
  request_id INT AUTO_INCREMENT PRIMARY KEY,
  farmer_id INT NOT NULL,
  crop_type VARCHAR(80) NOT NULL,
  problem_description TEXT NOT NULL,
  status ENUM('open','answered') NOT NULL DEFAULT 'open',
  expert_reply TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Crop Monitoring
CREATE TABLE IF NOT EXISTS crop_monitoring (
  crop_id INT AUTO_INCREMENT PRIMARY KEY,
  farmer_id INT NOT NULL,
  crop_name VARCHAR(120) NOT NULL,
  stage VARCHAR(120) NOT NULL,
  date DATE NOT NULL,
  notes TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Marketplace products
CREATE TABLE IF NOT EXISTS marketplace (
  product_id INT AUTO_INCREMENT PRIMARY KEY,
  seller_id INT NOT NULL,
  product_name VARCHAR(120) NOT NULL,
  category VARCHAR(80) NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  stock INT NOT NULL DEFAULT 0,
  description TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (seller_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Marketplace transactions
CREATE TABLE IF NOT EXISTS marketplace_transactions (
  txn_id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  buyer_id INT NOT NULL,
  quantity INT NOT NULL,
  total_amount DECIMAL(12,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES marketplace(product_id) ON DELETE CASCADE,
  FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Storage
CREATE TABLE IF NOT EXISTS storage (
  storage_id INT AUTO_INCREMENT PRIMARY KEY,
  facility_name VARCHAR(150) NOT NULL,
  capacity INT NOT NULL,
  available_capacity INT NOT NULL,
  price_per_unit DECIMAL(10,2) NOT NULL,
  location VARCHAR(150) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Logistics
CREATE TABLE IF NOT EXISTS logistics (
  transport_id INT AUTO_INCREMENT PRIMARY KEY,
  farmer_id INT NOT NULL,
  pickup_location VARCHAR(150) NOT NULL,
  drop_location VARCHAR(150) NOT NULL,
  vehicle_type VARCHAR(80) NOT NULL,
  cost DECIMAL(10,2) NOT NULL,
  status VARCHAR(40) NOT NULL DEFAULT 'requested',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;


