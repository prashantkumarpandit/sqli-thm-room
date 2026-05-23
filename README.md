# SQLi Labs: TryHackMe-Style Interactive SQL Injection Suite 🚀

Welcome to the **SQL Injection Training Lab Suite**, a comprehensive, self-contained 5-in-1 laboratory environment designed to practice, understand, and exploit different types of SQL Injection (SQLi) vulnerabilities in a controlled, educational environment. 

This suite features a professional, TryHackMe-style gamified dashboard that tracks your progress, lists task instructions, provides hint cheat-sheets, and automatically celebrates your breach with visual alerts and frequency sound effects!

---

## 📁 Repository Structure (Monorepo)

This is an all-in-one package containing the main dashboard portal and **4 distinct vulnerable target systems** running locally on different ports:

*   **Root Folder (`/`)**: Serves the main TryHackMe-style Portal dashboard (`app.py` ➡️ Port `5000`).
*   **`labs/sqli_lab/`** ➡️ **Task 1: Basic SQL Injection** (SQLite backend simulating general injection - Port `5001`).
*   **`labs/sqli_login_lab/`** ➡️ **Task 2: SQL Login Bypass** (Vulnerable administrative login form - Port `5002`).
*   **`labs/sqli_oracle_lab/`** ➡️ **Task 3: Oracle Syntax Injection** (Simulating Oracle database syntax rules - Port `5003`).
*   **`labs/sqli_mysql_lab/`** ➡️ **Task 4: MySQL Syntax & Schema Dump** (Simulating MySQL constraints - Port `5004`).

---

## ⚡ Smart Portability Feature (Dynamic IP Auto-Resolution)

You do not need to worry about static IP constraints or local VM configuration! This suite integrates a **Dynamic IP Resolution Engine**:
*   When the TryHackMe dashboard is served on any network interface (e.g., `localhost`, your local VM IP `10.0.2.15`, or local network IP `192.168.x.x`), all links to target machines dynamically translate and align to use the **current browsing host** on their respective ports (`5001`-`5004`).
*   This ensures seamless portability; just deploy the code anywhere, and it works instantly!

---

## 🛠️ Setup & Installation Guide

### 1. Prerequisites
Ensure you have **Python 3** and **Flask** installed on your system.
If you don't have Flask, install it using pip:
```bash
pip3 install Flask
```

### 2. Step-by-Step Launch Procedure

To run the complete lab environment, you need to start the main portal and the target lab instances you want to pentest.

#### Step A: Launch the Main TryHackMe Dashboard
Navigate to the root directory and start the Flask web server:
```bash
cd sqli_thm_room
python3 app.py
```
*   **Dashboard URL**: Open **`http://localhost:5000`** in your web browser.

#### Step B: Launch Target Machines (Individual Labs)
Open separate terminals and start the target servers for the tasks you want to execute:

*   **Start Task 1 (Basic SQLi Lab - Port 5001)**:
    ```bash
    cd sqli_thm_room/labs/sqli_lab
    python3 app.py
    ```
*   **Start Task 2 (Login Bypass Lab - Port 5002)**:
    ```bash
    cd sqli_thm_room/labs/sqli_login_lab
    python3 app.py
    ```
*   **Start Task 3 (Oracle Syntax Lab - Port 5003)**:
    ```bash
    cd sqli_thm_room/labs/sqli_oracle_lab
    python3 app.py
    ```
*   **Start Task 4 (MySQL Syntax Lab - Port 5004)**:
    ```bash
    cd sqli_thm_room/labs/sqli_mysql_lab
    python3 app.py
    ```

---

## 🎯 Learning & Exploitation Objectives

1.  **Task 1 (Basic SQLi)**: Bypass input sanitization, fetch hidden data rows, and understand error outputs.
2.  **Task 2 (Login Bypass)**: Leverage logical operators (`OR '1'='1`) to bypass strict authentication screens without credentials.
3.  **Task 3 (Oracle Syntax)**: Learn Oracle database constraints (e.g., requirement of `FROM dual` in dual queries) and perform banner extraction.
4.  **Task 4 (MySQL Syntax)**: Extract structured database tables using MySQL dialect patterns.

---

## ⚠️ Disclaimer
This repository is created strictly for **educational and authorized security training purposes**. Do not run these exploits against unauthorized targets. Play safe, secure the web!
