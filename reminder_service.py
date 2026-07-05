
import pandas as pd
import smtplib
import time
import os
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from email_config import SENDER_EMAIL, APP_PASSWORD


REMINDER_FILE = "medicine_reminders.csv"
SENT_LOG_FILE = "sent_log.csv"


def send_email(receiver_email, medicine_name, dosage, instructions, reminder_time):
    subject = "Medicine Reminder Alert"

    body = f"""
Medicine Reminder Alert

Medicine Name: {medicine_name}
Dosage: {dosage}
Instructions: {instructions}
Reminder Time: {reminder_time}

Please take your medicine on time.

Note: This is an automated reminder from MediGuard AI.
"""

    message = MIMEMultipart()
    message["From"] = SENDER_EMAIL
    message["To"] = receiver_email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, receiver_email, message.as_string())
        server.quit()

        print(f"Email sent to {receiver_email} for {medicine_name}")
        return True

    except Exception as e:
        print("Email sending failed:", e)
        return False


def load_sent_log():
    if os.path.exists(SENT_LOG_FILE):
        return pd.read_csv(SENT_LOG_FILE)

    return pd.DataFrame(columns=[
        "Medicine_Name",
        "Receiver_Email",
        "Reminder_Time",
        "Sent_Date"
    ])


def save_sent_log(sent_log):
    sent_log.to_csv(SENT_LOG_FILE, index=False)


def already_sent(sent_log, medicine_name, receiver_email, reminder_time, today_date):
    if sent_log.empty:
        return False

    matched = sent_log[
        (sent_log["Medicine_Name"] == medicine_name) &
        (sent_log["Receiver_Email"] == receiver_email) &
        (sent_log["Reminder_Time"] == reminder_time) &
        (sent_log["Sent_Date"] == today_date)
    ]

    return not matched.empty


def check_reminders():
    if not os.path.exists(REMINDER_FILE):
        print("No reminder file found.")
        return

    reminders_df = pd.read_csv(REMINDER_FILE)

    if reminders_df.empty:
        print("No reminders saved.")
        return

    current_time = datetime.now().strftime("%H:%M")
    today_date = datetime.now().strftime("%Y-%m-%d")

    sent_log = load_sent_log()

    due_reminders = reminders_df[reminders_df["Reminder_Time"] == current_time]

    if due_reminders.empty:
        print(f"No reminder due at {current_time}")
        return

    for index, row in due_reminders.iterrows():
        medicine_name = str(row["Medicine_Name"])
        dosage = str(row["Dosage"])
        instructions = str(row["Instructions"])
        reminder_time = str(row["Reminder_Time"])
        receiver_email = str(row["Receiver_Email"])

        if already_sent(sent_log, medicine_name, receiver_email, reminder_time, today_date):
            print(f"Already sent today: {medicine_name} at {reminder_time}")
            continue

        email_sent = send_email(
            receiver_email,
            medicine_name,
            dosage,
            instructions,
            reminder_time
        )

        if email_sent:
            new_log = pd.DataFrame([{
                "Medicine_Name": medicine_name,
                "Receiver_Email": receiver_email,
                "Reminder_Time": reminder_time,
                "Sent_Date": today_date
            }])

            sent_log = pd.concat([sent_log, new_log], ignore_index=True)
            save_sent_log(sent_log)


print("MediGuard AI Reminder Service Started...")
print("Keep this file running for automatic Gmail alerts.")

while True:
    check_reminders()
    time.sleep(30)
