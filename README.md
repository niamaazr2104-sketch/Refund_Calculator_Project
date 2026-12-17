# Refund Calculator Program:
A simple Refund Calculator built with C that calculates the refund amount and remaining cost based on the original price, refund percentage, and additional fees.

## Project Overview:
The application calculates how much money a customer receives back after applying a refund percentage and deducting fees.

### Calculation Formula:
Refund Amount: (Original Price × Refund Percentage / 100) - Fees

### Example:
Original Price: 200 
Refund Percentage: 50
Fees: 10
Refund Amount: 90

# We Used:
- C – Core refund calculation logic.
- HTML, CSS, JavaScript – Web interface.
- Python – Web server.
- Docker – Application containerization.
- Kubernetes – Container orchestration.
- GitHub Actions – CI.


## Running the Application

### 1. Build the Docker Image: docker build -t refund:1.1 .

### 2. Run the Application: docker run --rm refund:1.1 200 50 10

### 3. Run Tests: bash test.sh


## The application rejects invalid inputs, including:
- Negative values.
- Percentages greater than 100%.
- Non-numeric inputs.
- Missing input values.

## Main Definitions:
*Docker: open-source platform that provides a way to build, ship, and run applications in isolated environments called containers.
*Image: a snapshot of the computer program and everything it needs to run embedded in it. 
*Kubernetes: open-source container orchestration system for automating software deployment, scaling, and management.
*Kubectl: A tool for sending instructions to the cluster.
