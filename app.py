import streamlit as st
import pandas as pd
import requests
import joblib
import os
from datetime import datetime, time


# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="MediGuard AI",
    page_icon="💊",
    layout="wide"
)


# ---------------- TITLE ----------------
st.title("💊 MediGuard AI")
st.subheader("Smart Medicine Reminder, Medicine Detail Finder and Health Risk Alert System")


# ---------------- LOAD MODEL ----------------
try:
    model = joblib.load("health_risk_model.pkl")
except FileNotFoundError:
    st.error("health_risk_model.pkl file not found. Please train and save model first.")
    st.stop()


# ---------------- SIDEBAR MENU ----------------
menu = st.sidebar.radio(
    "Select Module",
    [
        "Home",
        "Medicine Reminder",
        "Medicine Detail Finder",
        "Health Risk Prediction"
    ]
)


# ---------------- COMMON FUNCTIONS ----------------
def get_first_value(data, key, default="Not available"):
    value = data.get(key, default)

    if isinstance(value, list):
        if len(value) > 0:
            return value[0]
        return default

    if value:
        return value

    return default


def short_text(text, limit=2500):
    if text == "Not available":
        return text

    text = str(text)

    if len(text) > limit:
        return text[:limit] + "..."

    return text


def detect_medicine_type(route, dosage_form, product_name):
    combined_text = f"{route} {dosage_form} {product_name}".lower()

    if "injection" in combined_text or "intravenous" in combined_text or "intramuscular" in combined_text:
        return "Injection / Injectable Medicine"

    if "tablet" in combined_text:
        return "Tablet"

    if "capsule" in combined_text:
        return "Capsule"

    if "syrup" in combined_text or "solution" in combined_text:
        return "Syrup / Solution"

    if "cream" in combined_text or "ointment" in combined_text:
        return "Cream / Ointment"

    if "drop" in combined_text:
        return "Drops"

    return "Not clearly identified"



LOCAL_MEDICINE_DATABASE = {
    "paracetamol": {
        "Brand Name": "Paracetamol / Common brands: Dolo, Crocin, Calpol",
        "Generic Name": "Paracetamol (also known as Acetaminophen in some countries)",
        "Substance / Active Ingredient": "Paracetamol",
        "Manufacturer": "Varies by brand",
        "Product Type": "Human OTC / Prescription medicine depending on strength and country",
        "Medicine Type": "Tablet / Syrup / Suspension",
        "Route": "Oral",
        "Dosage Form": "Tablet, syrup, suspension",
        "Uses / Indications": "Commonly used for fever and mild to moderate pain relief.",
        "Dosage and Administration": "Use only as advised by a doctor or as written on the medicine label.",
        "Warnings": "Do not exceed the recommended dose. High dose can harm the liver. Avoid mixing multiple medicines that contain paracetamol.",
        "Side Effects / Adverse Reactions": "Usually well tolerated. Some people may experience nausea, allergy, or stomach discomfort.",
        "Contraindications": "Avoid or consult doctor in severe liver disease or allergy to paracetamol.",
        "Drug Interactions": "May interact with alcohol and some liver-affecting medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose can be serious and may cause liver damage. Seek medical help immediately."
    },
    "aspirin": {
        "Brand Name": "Aspirin",
        "Generic Name": "Aspirin / Acetylsalicylic Acid",
        "Substance / Active Ingredient": "Aspirin",
        "Manufacturer": "Varies by brand",
        "Product Type": "Human OTC / Prescription medicine depending on use",
        "Medicine Type": "Tablet",
        "Route": "Oral",
        "Dosage Form": "Tablet",
        "Uses / Indications": "Used for pain, fever, inflammation, and in some cases as a blood thinner when prescribed.",
        "Dosage and Administration": "Use only as advised by a doctor or as written on the medicine label.",
        "Warnings": "May increase bleeding risk. Avoid in stomach ulcer, bleeding disorder, or aspirin allergy unless doctor advises.",
        "Side Effects / Adverse Reactions": "Stomach irritation, acidity, nausea, bleeding risk, allergy.",
        "Contraindications": "Avoid in aspirin allergy, active bleeding, or severe stomach ulcer unless doctor advises.",
        "Drug Interactions": "May interact with blood thinners, NSAIDs, and some other medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose can be dangerous. Seek medical help immediately."
    },
    "ibuprofen": {
        "Brand Name": "Ibuprofen / Common brands: Brufen, Advil",
        "Generic Name": "Ibuprofen",
        "Substance / Active Ingredient": "Ibuprofen",
        "Manufacturer": "Varies by brand",
        "Product Type": "NSAID pain relief medicine",
        "Medicine Type": "Tablet / Suspension",
        "Route": "Oral",
        "Dosage Form": "Tablet, capsule, suspension",
        "Uses / Indications": "Commonly used for pain, fever, and inflammation.",
        "Dosage and Administration": "Use only as advised by a doctor or as written on the medicine label.",
        "Warnings": "May cause stomach irritation. Avoid in severe kidney disease, stomach ulcer, or NSAID allergy unless doctor advises.",
        "Side Effects / Adverse Reactions": "Acidity, stomach pain, nausea, dizziness, allergy.",
        "Contraindications": "Avoid in NSAID allergy, active stomach ulcer, severe kidney disease unless doctor advises.",
        "Drug Interactions": "May interact with blood pressure medicines, blood thinners, and other NSAIDs.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose can cause stomach, kidney, or breathing problems. Seek medical help immediately."
    },
    "metformin": {
        "Brand Name": "Metformin / Common brands: Glycomet, Glucophage",
        "Generic Name": "Metformin",
        "Substance / Active Ingredient": "Metformin Hydrochloride",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antidiabetic medicine",
        "Medicine Type": "Tablet",
        "Route": "Oral",
        "Dosage Form": "Tablet / Extended release tablet",
        "Uses / Indications": "Used in Type 2 diabetes to help control blood sugar.",
        "Dosage and Administration": "Use only as prescribed by a doctor. Often taken with food to reduce stomach upset.",
        "Warnings": "Consult doctor in kidney disease, liver disease, dehydration, or before surgery.",
        "Side Effects / Adverse Reactions": "Nausea, loose motions, stomach discomfort, metallic taste.",
        "Contraindications": "Avoid in severe kidney disease or allergy unless doctor advises.",
        "Drug Interactions": "May interact with alcohol, contrast dye procedures, and some diabetes medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose or wrong use can cause low sugar or rare serious lactic acidosis. Seek medical help."
    },
    "amoxicillin": {
        "Brand Name": "Amoxicillin",
        "Generic Name": "Amoxicillin",
        "Substance / Active Ingredient": "Amoxicillin",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antibiotic",
        "Medicine Type": "Capsule / Tablet / Syrup",
        "Route": "Oral",
        "Dosage Form": "Capsule, tablet, oral suspension",
        "Uses / Indications": "Antibiotic used for some bacterial infections when prescribed.",
        "Dosage and Administration": "Use only on doctor's prescription and complete the full course.",
        "Warnings": "Do not use for viral fever/cold unless doctor prescribes. Avoid if allergic to penicillin antibiotics.",
        "Side Effects / Adverse Reactions": "Loose motions, nausea, rash, allergy.",
        "Contraindications": "Avoid in penicillin allergy unless doctor advises.",
        "Drug Interactions": "May interact with some blood thinners and other medicines.",
        "Storage Information": "Store tablets/capsules in a cool dry place. Prepared syrup may need special storage as per label.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose can cause stomach upset or other problems. Seek medical help."
    },
    "azithromycin": {
        "Brand Name": "Azithromycin / Common brands: Azithral, Zithromax",
        "Generic Name": "Azithromycin",
        "Substance / Active Ingredient": "Azithromycin",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antibiotic",
        "Medicine Type": "Tablet / Syrup",
        "Route": "Oral",
        "Dosage Form": "Tablet, oral suspension",
        "Uses / Indications": "Antibiotic used for some bacterial infections when prescribed.",
        "Dosage and Administration": "Use only on doctor's prescription and complete the course.",
        "Warnings": "Do not self-medicate. Consult doctor if heart rhythm problem or liver disease.",
        "Side Effects / Adverse Reactions": "Nausea, loose motions, stomach pain, headache.",
        "Contraindications": "Avoid in allergy to azithromycin/macrolide antibiotics unless doctor advises.",
        "Drug Interactions": "May interact with some heart rhythm medicines and antacids.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose can cause stomach upset or other symptoms. Seek medical help."
    },
    "cetirizine": {
        "Brand Name": "Cetirizine / Common brands: Cetzine",
        "Generic Name": "Cetirizine",
        "Substance / Active Ingredient": "Cetirizine Hydrochloride",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antihistamine",
        "Medicine Type": "Tablet / Syrup",
        "Route": "Oral",
        "Dosage Form": "Tablet, syrup",
        "Uses / Indications": "Used for allergy symptoms like sneezing, runny nose, itching, and watery eyes.",
        "Dosage and Administration": "Use only as advised by a doctor or label.",
        "Warnings": "May cause sleepiness. Avoid driving if drowsy.",
        "Side Effects / Adverse Reactions": "Sleepiness, dry mouth, tiredness, dizziness.",
        "Contraindications": "Consult doctor in severe kidney disease or allergy.",
        "Drug Interactions": "Alcohol or sedative medicines may increase sleepiness.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Overdose may cause excessive sleepiness or restlessness. Seek medical help."
    },
    "pantoprazole": {
        "Brand Name": "Pantoprazole / Common brands: Pantocid",
        "Generic Name": "Pantoprazole",
        "Substance / Active Ingredient": "Pantoprazole Sodium",
        "Manufacturer": "Varies by brand",
        "Product Type": "Acidity / acid reflux medicine",
        "Medicine Type": "Tablet / Injection",
        "Route": "Oral / Injectable",
        "Dosage Form": "Tablet, injection",
        "Uses / Indications": "Used for acidity, acid reflux, and stomach ulcer related conditions when advised.",
        "Dosage and Administration": "Use only as advised by a doctor or label.",
        "Warnings": "Long-term use should be under medical supervision.",
        "Side Effects / Adverse Reactions": "Headache, nausea, stomach discomfort, gas.",
        "Contraindications": "Avoid in allergy to pantoprazole.",
        "Drug Interactions": "May interact with some antifungal, HIV, and blood thinner medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Seek medical help if overdose occurs."
    },
    "omeprazole": {
        "Brand Name": "Omeprazole",
        "Generic Name": "Omeprazole",
        "Substance / Active Ingredient": "Omeprazole",
        "Manufacturer": "Varies by brand",
        "Product Type": "Acidity / acid reflux medicine",
        "Medicine Type": "Capsule / Tablet",
        "Route": "Oral",
        "Dosage Form": "Capsule, tablet",
        "Uses / Indications": "Used for acidity, acid reflux, and ulcer-related conditions when advised.",
        "Dosage and Administration": "Use only as advised by a doctor or label.",
        "Warnings": "Long-term use should be under medical supervision.",
        "Side Effects / Adverse Reactions": "Headache, nausea, stomach discomfort, gas.",
        "Contraindications": "Avoid in allergy to omeprazole.",
        "Drug Interactions": "May interact with some antifungal, HIV, and blood thinner medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Seek medical help if overdose occurs."
    },
    "cefixime": {
        "Brand Name": "Cefixime",
        "Generic Name": "Cefixime",
        "Substance / Active Ingredient": "Cefixime",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antibiotic",
        "Medicine Type": "Tablet / Syrup",
        "Route": "Oral",
        "Dosage Form": "Tablet, oral suspension",
        "Uses / Indications": "Antibiotic used for some bacterial infections when prescribed.",
        "Dosage and Administration": "Use only on doctor's prescription and complete the course.",
        "Warnings": "Do not self-medicate. Inform doctor about antibiotic allergy.",
        "Side Effects / Adverse Reactions": "Loose motions, nausea, stomach discomfort, rash.",
        "Contraindications": "Avoid in cephalosporin allergy unless doctor advises.",
        "Drug Interactions": "May interact with some blood thinners and other medicines.",
        "Storage Information": "Store in a cool and dry place away from children.",
        "Pregnancy Information": "Use only after doctor consultation.",
        "Overdose Information": "Seek medical help if overdose occurs."
    },
    "insulin": {
        "Brand Name": "Insulin",
        "Generic Name": "Insulin",
        "Substance / Active Ingredient": "Insulin",
        "Manufacturer": "Varies by brand",
        "Product Type": "Antidiabetic injectable medicine",
        "Medicine Type": "Injection / Injectable Medicine",
        "Route": "Subcutaneous injection",
        "Dosage Form": "Injection / Pen / Vial",
        "Uses / Indications": "Used to control blood sugar in diabetes when prescribed.",
        "Dosage and Administration": "Use strictly as prescribed by a doctor. Dose and timing depend on patient condition.",
        "Warnings": "Wrong dose can cause low blood sugar. Patient should know symptoms of hypoglycemia.",
        "Side Effects / Adverse Reactions": "Low blood sugar, sweating, shakiness, injection site reaction.",
        "Contraindications": "Do not use during low blood sugar episode unless doctor advises.",
        "Drug Interactions": "Many medicines can affect blood sugar. Consult doctor.",
        "Storage Information": "Store as per label. Many insulin products require refrigeration before opening.",
        "Pregnancy Information": "Use only under doctor supervision.",
        "Overdose Information": "Overdose can cause severe low sugar. Seek emergency medical help."
    },
    "ors": {
        "Brand Name": "ORS",
        "Generic Name": "Oral Rehydration Salts",
        "Substance / Active Ingredient": "Glucose and electrolytes",
        "Manufacturer": "Varies by brand",
        "Product Type": "Rehydration solution",
        "Medicine Type": "Powder / Solution",
        "Route": "Oral",
        "Dosage Form": "Sachet / liquid",
        "Uses / Indications": "Used to help prevent dehydration during loose motions, vomiting, or heat-related fluid loss.",
        "Dosage and Administration": "Mix and use exactly as written on the packet. Do not make too concentrated.",
        "Warnings": "Severe dehydration, blood in stool, persistent vomiting, or very weak patient needs medical help.",
        "Side Effects / Adverse Reactions": "Usually safe when prepared correctly.",
        "Contraindications": "Consult doctor in severe kidney disease or fluid restriction.",
        "Drug Interactions": "Generally minimal, but consult doctor in serious illness.",
        "Storage Information": "Use prepared solution within the time mentioned on the packet.",
        "Pregnancy Information": "Use after doctor consultation if needed.",
        "Overdose Information": "Incorrect preparation may disturb salts in body. Seek medical help if symptoms worsen."
    }
}

MEDICINE_ALIASES = {
    "dolo": "paracetamol",
    "dolo650": "paracetamol",
    "dolo 650": "paracetamol",
    "crocin": "paracetamol",
    "calpol": "paracetamol",
    "acetaminophen": "paracetamol",
    "brufen": "ibuprofen",
    "advil": "ibuprofen",
    "glycomet": "metformin",
    "glucophage": "metformin",
    "azithral": "azithromycin",
    "zithromax": "azithromycin",
    "cetzine": "cetirizine",
    "pantocid": "pantoprazole",
    "panto": "pantoprazole",
    "augmentin": "amoxicillin",
    "amoxycillin": "amoxicillin",
    "electral": "ors"
}


def clean_medicine_key(name):
    return str(name).strip().lower().replace("-", " ").replace("_", " ")


def get_local_medicine_details(name):
    key = clean_medicine_key(name)
    compact_key = key.replace(" ", "")

    if key in LOCAL_MEDICINE_DATABASE:
        return LOCAL_MEDICINE_DATABASE[key]

    if key in MEDICINE_ALIASES:
        return LOCAL_MEDICINE_DATABASE.get(MEDICINE_ALIASES[key])

    if compact_key in MEDICINE_ALIASES:
        return LOCAL_MEDICINE_DATABASE.get(MEDICINE_ALIASES[compact_key])

    for medicine_key, details in LOCAL_MEDICINE_DATABASE.items():
        if key in medicine_key or medicine_key in key:
            return details

    return None


def search_openfda_medicine(name):
    base_url = "https://api.fda.gov/drug/label.json"
    name = str(name).strip()

    if not name:
        return None

    queries = [
        f'openfda.brand_name:"{name}"',
        f'openfda.generic_name:"{name}"',
        f'openfda.substance_name:"{name}"',
        f'openfda.brand_name:{name}',
        f'openfda.generic_name:{name}',
        f'openfda.substance_name:{name}'
    ]

    for query in queries:
        try:
            params = {
                "search": query,
                "limit": 5
            }

            response = requests.get(base_url, params=params, timeout=15)

            if response.status_code == 200:
                data = response.json()
                if "results" in data and len(data["results"]) > 0:
                    return data["results"]

        except requests.exceptions.ConnectionError:
            return None

        except requests.exceptions.Timeout:
            return None

        except Exception:
            return None

    return None


def extract_medicine_details(med):
    openfda = med.get("openfda", {})

    brand_name = get_first_value(openfda, "brand_name")
    generic_name = get_first_value(openfda, "generic_name")
    manufacturer = get_first_value(openfda, "manufacturer_name")
    product_type = get_first_value(openfda, "product_type")
    route = get_first_value(openfda, "route")
    substance_name = get_first_value(openfda, "substance_name")
    dosage_form = get_first_value(openfda, "dosage_form")

    product_name = f"{brand_name} {generic_name}"
    medicine_type = detect_medicine_type(route, dosage_form, product_name)

    details = {
        "Brand Name": brand_name,
        "Generic Name": generic_name,
        "Substance / Active Ingredient": substance_name,
        "Manufacturer": manufacturer,
        "Product Type": product_type,
        "Medicine Type": medicine_type,
        "Route": route,
        "Dosage Form": dosage_form,
        "Uses / Indications": get_first_value(
            med,
            "indications_and_usage",
            get_first_value(med, "purpose")
        ),
        "Dosage and Administration": get_first_value(
            med,
            "dosage_and_administration"
        ),
        "Warnings": get_first_value(
            med,
            "warnings",
            get_first_value(med, "boxed_warning")
        ),
        "Side Effects / Adverse Reactions": get_first_value(
            med,
            "adverse_reactions"
        ),
        "Contraindications": get_first_value(
            med,
            "contraindications"
        ),
        "Drug Interactions": get_first_value(
            med,
            "drug_interactions"
        ),
        "Storage Information": get_first_value(
            med,
            "storage_and_handling"
        ),
        "Pregnancy Information": get_first_value(
            med,
            "pregnancy"
        ),
        "Overdose Information": get_first_value(
            med,
            "overdosage"
        )
    }

    return details


def normalize_time(t):
    t = str(t).strip()
    t = t.replace(".", ":")

    if ":" not in t:
        return "00:00"

    parts = t.split(":")
    hour = int(parts[0])
    minute = int(parts[1])

    return f"{hour:02d}:{minute:02d}"


def time_to_minutes(t):
    t = normalize_time(t)
    hour, minute = t.split(":")
    return int(hour) * 60 + int(minute)


# ---------------- HOME PAGE ----------------
if menu == "Home":
    st.header("Welcome to MediGuard AI")

    st.write("""
    MediGuard AI is a healthcare-based project that provides:

    1. Medicine Reminder  
    2. Automatic Gmail Alert  
    3. Medicine Detail Finder  
    4. Health Risk Prediction using Machine Learning  
    """)

    st.subheader("Project Objective")

    st.write("""
    The objective of this project is to help users take medicines on time, fetch medicine details,
    and predict basic health risk using machine learning.
    """)

    st.info("Select any module from the sidebar.")


# ---------------- MEDICINE REMINDER PAGE ----------------
elif menu == "Medicine Reminder":
    st.header("⏰ Medicine Reminder with Automatic Gmail Alert")

    reminder_file = "medicine_reminders.csv"
    sent_log_file = "sent_log.csv"

    required_columns = [
        "Medicine_Name",
        "Dosage",
        "Reminder_Time",
        "Instructions",
        "Receiver_Email"
    ]

    def create_empty_reminder_file():
        empty_df = pd.DataFrame(columns=required_columns)
        empty_df.to_csv(reminder_file, index=False)
        return empty_df

    try:
        reminders_df = pd.read_csv(reminder_file)

        for col in required_columns:
            if col not in reminders_df.columns:
                reminders_df[col] = ""

        reminders_df = reminders_df[required_columns]

        if not reminders_df.empty:
            reminders_df["Reminder_Time"] = reminders_df["Reminder_Time"].apply(normalize_time)

        reminders_df.to_csv(reminder_file, index=False)

    except FileNotFoundError:
        reminders_df = create_empty_reminder_file()

    st.subheader("➕ Add New Reminder")

    medicine_name = st.text_input("Enter Medicine Name", placeholder="Example: Paracetamol")
    dosage = st.text_input("Enter Dosage", placeholder="Example: 1 tablet")
    instructions = st.text_input("Instructions", placeholder="Example: After food")
    receiver_email = st.text_input("Receiver Email", placeholder="example@gmail.com")
    reminder_time = st.time_input("Select Reminder Time", value=time(9, 0))

    if st.button("Save Reminder"):
        if medicine_name and dosage and receiver_email:
            new_reminder = pd.DataFrame([{
                "Medicine_Name": medicine_name,
                "Dosage": dosage,
                "Reminder_Time": reminder_time.strftime("%H:%M"),
                "Instructions": instructions,
                "Receiver_Email": receiver_email
            }])

            reminders_df = pd.concat([reminders_df, new_reminder], ignore_index=True)
            reminders_df.to_csv(reminder_file, index=False)

            st.success("Reminder saved successfully!")
            st.rerun()
        else:
            st.error("Please enter medicine name, dosage and receiver email.")

    st.divider()

    st.subheader("📋 Saved Reminders")

    reminders_df = pd.read_csv(reminder_file)

    for col in required_columns:
        if col not in reminders_df.columns:
            reminders_df[col] = ""

    reminders_df = reminders_df[required_columns]

    if not reminders_df.empty:
        reminders_df["Reminder_Time"] = reminders_df["Reminder_Time"].apply(normalize_time)
        reminders_df.to_csv(reminder_file, index=False)

    if reminders_df.empty:
        st.info("No reminders saved yet.")
    else:
        st.dataframe(reminders_df, use_container_width=True)

        st.subheader("🗑️ Delete Saved Reminder")

        reminder_options = []

        for index, row in reminders_df.iterrows():
            option = (
                f"{index} - {row['Medicine_Name']} | "
                f"{row['Dosage']} | "
                f"{row['Reminder_Time']} | "
                f"{row['Receiver_Email']}"
            )
            reminder_options.append(option)

        selected_reminder = st.selectbox(
            "Select reminder to delete",
            reminder_options
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Delete Selected Reminder"):
                selected_index = int(selected_reminder.split(" - ")[0])

                deleted_row = reminders_df.loc[selected_index]

                reminders_df = reminders_df.drop(selected_index)
                reminders_df = reminders_df.reset_index(drop=True)
                reminders_df.to_csv(reminder_file, index=False)

                if os.path.exists(sent_log_file):
                    try:
                        sent_log_df = pd.read_csv(sent_log_file)

                        if not sent_log_df.empty:
                            sent_log_df = sent_log_df[
                                ~(
                                    (sent_log_df["Medicine_Name"] == deleted_row["Medicine_Name"]) &
                                    (sent_log_df["Receiver_Email"] == deleted_row["Receiver_Email"]) &
                                    (sent_log_df["Reminder_Time"] == deleted_row["Reminder_Time"])
                                )
                            ]

                            sent_log_df.to_csv(sent_log_file, index=False)

                    except Exception:
                        pass

                st.success("Reminder deleted successfully!")
                st.rerun()

        with col2:
            if st.button("Delete All Reminders"):
                reminders_df = create_empty_reminder_file()

                if os.path.exists(sent_log_file):
                    os.remove(sent_log_file)

                st.success("All reminders deleted successfully!")
                st.rerun()

    st.divider()

    st.subheader("🔔 Reminder Status")

    current_time = datetime.now().strftime("%H:%M")
    current_time = normalize_time(current_time)

    st.write("Current Time:", current_time)

    if reminders_df.empty:
        st.info("No reminders available.")
    else:
        reminders_df["Reminder_Time"] = reminders_df["Reminder_Time"].apply(normalize_time)

        current_minutes = time_to_minutes(current_time)

        reminders_df["Reminder_Minutes"] = reminders_df["Reminder_Time"].apply(time_to_minutes)

        due_reminders = reminders_df[reminders_df["Reminder_Minutes"] <= current_minutes]
        upcoming_reminders = reminders_df[reminders_df["Reminder_Minutes"] > current_minutes]

        if not due_reminders.empty:
            st.error("Medicine reminder due!")

            for index, row in due_reminders.iterrows():
                st.write("Medicine:", row["Medicine_Name"])
                st.write("Dosage:", row["Dosage"])
                st.write("Instructions:", row["Instructions"])
                st.write("Reminder Time:", row["Reminder_Time"])
                st.write("Email:", row["Receiver_Email"])
                st.divider()
        else:
            st.info("No medicine due at this time.")

        st.subheader("⏳ Upcoming Reminders")

        if not upcoming_reminders.empty:
            st.dataframe(
                upcoming_reminders[[
                    "Medicine_Name",
                    "Dosage",
                    "Reminder_Time",
                    "Instructions",
                    "Receiver_Email"
                ]],
                use_container_width=True
            )
        else:
            st.info("No upcoming reminders today.")

    if st.button("Refresh Reminder Status"):
        st.rerun()

    st.warning(
        "Automatic Gmail alert will be sent only when reminder_service.py is running in background."
    )



# ---------------- MEDICINE DETAIL FINDER PAGE ----------------
elif menu == "Medicine Detail Finder":
    st.header("🔍 Medicine Detail Finder")

    st.write(
        "Enter medicine name."

    )


    medicine_name = st.text_input(
        "Enter Medicine Name",
        placeholder="Example: Paracetamol, Dolo 650, Aspirin, Metformin"
    )

    if st.button("Get Medicine Details"):
        if not medicine_name:
            st.error("Please enter a medicine name.")
        else:
            local_details = get_local_medicine_details(medicine_name)

            with st.spinner("Searching medicine details..."):
                results = search_openfda_medicine(medicine_name)

            if results is not None:
                st.success(f"{len(results)} online matching result(s) found.")

                for i, med in enumerate(results):
                    details = extract_medicine_details(med)

                    title = details.get("Brand Name", "Medicine Result")

                    with st.expander(f"Online Result {i + 1}: {title}", expanded=(i == 0)):
                        for key, value in details.items():
                            st.markdown(f"### {key}")
                            st.write(short_text(value))


            elif local_details is not None:

                title = local_details.get("Brand Name", medicine_name)

                with st.expander(f"Local Result: {title}", expanded=True):
                    for key, value in local_details.items():
                        st.markdown(f"### {key}")
                        st.write(short_text(value))


            else:
                st.error("Medicine details not found.")
                st.info(
                    "Try common/generic names like Paracetamol, Aspirin, Metformin, Ibuprofen, "
                    "Amoxicillin, Azithromycin, Cetirizine, Pantoprazole, Cefixime, Insulin, or ORS."
                )



# ---------------- HEALTH RISK PREDICTION PAGE ----------------
elif menu == "Health Risk Prediction":
    st.header("🩺 Health Risk Prediction")

    st.write("Enter patient health details to predict basic risk level.")

    age = st.number_input("Age", min_value=1, max_value=100, value=25)

    systolic_bp = st.number_input(
        "Systolic BP",
        min_value=70,
        max_value=220,
        value=120
    )

    diastolic_bp = st.number_input(
        "Diastolic BP",
        min_value=40,
        max_value=140,
        value=80
    )

    sugar = st.number_input(
        "Sugar Level",
        min_value=50,
        max_value=400,
        value=100
    )

    heart_rate = st.number_input(
        "Heart Rate",
        min_value=40,
        max_value=180,
        value=75
    )

    fever = st.selectbox("Fever", ["No", "Yes"])
    dizziness = st.selectbox("Dizziness", ["No", "Yes"])
    chest_pain = st.selectbox("Chest Pain", ["No", "Yes"])

    fever_value = 1 if fever == "Yes" else 0
    dizziness_value = 1 if dizziness == "Yes" else 0
    chest_pain_value = 1 if chest_pain == "Yes" else 0

    if st.button("Predict Health Risk"):
        input_data = pd.DataFrame([{
            "Age": age,
            "Systolic_BP": systolic_bp,
            "Diastolic_BP": diastolic_bp,
            "Sugar": sugar,
            "Heart_Rate": heart_rate,
            "Fever": fever_value,
            "Dizziness": dizziness_value,
            "Chest_Pain": chest_pain_value
        }])

        prediction = model.predict(input_data)[0]

        st.write("### Predicted Risk Level:")

        if prediction == "Low":
            st.success("Low Risk")
            st.write("Your health parameters look normal. Keep monitoring your health.")

        elif prediction == "Medium":
            st.warning("Medium Risk")
            st.write("Some health parameters are not normal. Monitor carefully and consider consulting a doctor.")

        else:
            st.error("High Risk")
            st.write("High risk detected. Please consult a doctor as soon as possible.")

        st.subheader("Entered Health Details")
        st.dataframe(input_data, use_container_width=True)

        if chest_pain_value == 1:
            st.error("Chest pain detected. Please seek medical help immediately.")