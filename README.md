# MediGuard AI

**Smart Medicine Reminder, Medicine Detail Finder & Health Risk Alert System**

A healthcare-oriented Streamlit application built during industrial training at Ziion Technology. MediGuard AI helps users manage medicine schedules, look up basic medicine information, and get an indicative health risk prediction based on health parameters.

> ⚠️ **Disclaimer:** This project is for educational purposes only. It does not provide medical diagnosis or advice. Always consult a doctor for real health decisions.

## Features

- 💊 **Smart Medicine Reminder** — Save medicine name, dosage, timing, and instructions. Automatically sends a Gmail alert via SMTP when a dose is due.
- 🔍 **Medicine Detail Finder** — Look up structured medicine information (uses, dosage, warnings, side effects, storage) using a public medicine label API.
- ⚠️ **Health Risk Alert System** — Enter basic health parameters (age, blood pressure, sugar, heart rate, symptoms) to get an indicative Low/Medium/High risk prediction using a trained Random Forest model (~88% accuracy).

## Tech Stack

- **Python**
- **Streamlit** — web interface
- **Pandas** — data handling (CSV storage)
- **Scikit-learn** — Random Forest classification model
- **Joblib** — model serialization
- **Requests** — API integration
- **SMTP (Gmail)** — automated email reminders

## Project Structure

| File | Purpose |
|------|---------|
| `app.py` | Main Streamlit application (UI and module logic) |
| `reminder_service.py` | Background script that checks reminders and sends Gmail alerts |
| `health_risk_dataset.csv` | Training dataset for the health risk model |
| `health_risk_model.pkl` | Saved Random Forest model |
| `email_config_example.py` | Example config format for email credentials (real config kept private) |

## Setup & Running

1. Clone the repository
   ```bash
   git clone https://github.com/ABHINANDAN-00/medigaurd-ai.git
   cd medigaurd-ai
   ```

2. Install dependencies
   ```bash
   pip install streamlit pandas requests scikit-learn joblib
   ```

3. Create your own `email_config.py` (based on `email_config_example.py`) with your sender email and Gmail app password — **never commit this file**.

4. Run the app
   ```bash
   streamlit run app.py
   ```

5. (Optional) Run the background reminder service in a separate terminal for automatic email alerts
   ```bash
   python reminder_service.py
   ```

## Note on Privacy

This repository does not include real reminder data, sent-email logs, or email credentials. `.gitignore` is configured to keep these files local only.

## Author

**Abhinandan Sharma**
B.Tech CSE, I.K. Gujral Punjab Technical University, Kapurthala
