-- Set up a dedicated database
CREATE DATABASE IF NOT EXISTS runsqls_db;
USE runsqls_db;

-- 1. Sample Tables (for running the SQL statements against)
CREATE TABLE status_table (
    id INT PRIMARY KEY,
    status_description VARCHAR(255)
);
INSERT INTO status_table (id, status_description) VALUES (1, 'Active'), (2, 'Inactive');

CREATE TABLE node_inventory (
    node_id INT PRIMARY KEY,
    region VARCHAR(100),
    location VARCHAR(100)
);
INSERT INTO node_inventory (node_id, region, location) VALUES (101, 'East', 'NYC'), (102, 'West', 'LA');

-- 2. Project Table 1: SQLStore (Stores the SQL statements)
CREATE TABLE SQLStore (
    id INT PRIMARY KEY,
    category VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    sql_statement TEXT NOT NULL
);

-- Insert sample records
INSERT INTO SQLStore (id, category, description, sql_statement) VALUES
(1, 'Simple', 'Count all records in status_table', 'SELECT count(*) FROM status_table;'),
(2, 'Medium', 'List node regions and locations', 'SELECT node_id, region, location FROM node_inventory;'),
(3, 'Complex', 'Select a specific region node', 'SELECT * FROM node_inventory WHERE region = "East";');


-- 3. Project Table 2: SQLStoreStatus (Stores the execution results)
CREATE TABLE SQLStoreStatus (
    execute_id INT PRIMARY KEY AUTO_INCREMENT,
    sql_store_id INT NOT NULL,
    source VARCHAR(100),
    request_time DATETIME NOT NULL,
    status VARCHAR(50) NOT NULL,
    output TEXT,
    FOREIGN KEY (sql_store_id) REFERENCES SQLStore(id)
);