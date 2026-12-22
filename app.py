import streamlit as st
import pandas as pd
from datetime import date, time
from supabase import create_client


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    # page_title="Hospital Management System",
    page_icon="assets/hms_logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# SUPABASE CONNECTION
# =========================================================

url = st.secrets.get("SUPABASE_URL", "")
key = st.secrets.get("SUPABASE_KEY", "")


@st.cache_resource
def init_supabase():
    return create_client(url, key)


supabase = init_supabase()


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    [data-testid="stSidebar"] {
        background-color: #EAF1F8;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #17365D;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
    }

    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.04);
    }

    .metric-title {
        color: #64748B;
        font-size: 14px;
    }

    .metric-value {
        color: #17365D;
        font-size: 30px;
        font-weight: bold;
    }

    .section-title {
        color: #17365D;
        font-size: 21px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# AUTHENTICATION
# =========================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False


if not st.session_state.authenticated:

    st.markdown(
        '<div class="main-title">Hospital Management System</div>',
        unsafe_allow_html=True
    )

    st.subheader("Login")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if login_button:

            if not username.strip() or not password:

                st.error(
                    "Please enter your username and password."
                )

            else:

                try:

                    # Convert username to its internal Auth identifier
                    login_email = (
                        f"{username.strip().lower()}@hms.com"
                    )

                    # Create authentication client
                    auth_client = create_client(url, key)

                    # Authenticate user
                    auth_response = (
                        auth_client.auth.sign_in_with_password({
                            "email": login_email,
                            "password": password
                        })
                    )

                    auth_user_id = str(
                        auth_response.user.id
                    )

                    # Retrieve system user profile
                    profile = (
                        auth_client.table("system_user")
                        .select(
                            "user_id, username, role_id, account_status"
                        )
                        .eq("auth_user_id", auth_user_id)
                        .single()
                        .execute()
                    )

                    if profile.data["account_status"] != "Active":

                        auth_client.auth.sign_out()

                        st.error(
                            "Your account is inactive."
                        )

                    else:

                        st.session_state.authenticated = True

                        st.session_state.auth_client = auth_client

                        st.session_state.user_profile = profile.data

                        st.rerun()

                except Exception as e:

                    st.error(f"Login failed: {e}")

    st.stop()


# =========================================================
# AUTHENTICATED DATABASE CLIENT
# =========================================================

db = st.session_state.auth_client


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.image("assets/hms_logo.png", width=190)

    st.caption("Hospital Management System")

    st.divider()

    # Display logged-in user
    user_profile = st.session_state.user_profile

    st.markdown(
        f"**Welcome, {user_profile['username']}**"
    )

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Select Module",
        [
            "Dashboard",
            "Patient Management",
            "Doctor Management",
            "Nurse Management",
            "Appointment Management",
            "Medical Records",
            "Laboratory",
            "Prescriptions",
            "Billing & Payments",
            "Notifications",
            "AI Assistance",
            "User Management"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    if st.button("Logout", use_container_width=True):

        try:
            db.auth.sign_out()
        except Exception:
            pass

        st.session_state.authenticated = False

        st.session_state.pop("auth_client", None)

        st.session_state.pop("user_profile", None)

        st.rerun()

    st.caption("Hospital Management System")

    st.caption("Academic Project")


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Hospital Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Welcome to the Hospital Management System'
        '</div>',
        unsafe_allow_html=True
    )

    try:

        # Retrieve dashboard counts from Supabase

        patients_count = (
            db.table("patient")
            .select("*", count="exact", head=True)
            .execute()
            .count
        )

        doctors_count = (
            db.table("doctor")
            .select("*", count="exact", head=True)
            .execute()
            .count
        )

        nurses_count = (
            db.table("nurse")
            .select("*", count="exact", head=True)
            .execute()
            .count
        )

        appointments_count = (
            db.table("appointment")
            .select("*", count="exact", head=True)
            .execute()
            .count
        )

        # KPI Cards

        st.write("")

        col1, col2, col3, col4 = st.columns(4)

        metrics = [
            ("Total Patients", patients_count, "👥"),
            ("Total Doctors", doctors_count, "👨‍⚕️"),
            ("Total Nurses", nurses_count, "🩺"),
            ("Total Appointments", appointments_count, "📅")
        ]

        for col, (title, value, icon) in zip(
            [col1, col2, col3, col4],
            metrics
        ):
            with col:
                card_html = f"""
<div class="metric-card">
    <div class="metric-title">{icon} {title}</div>
    <div class="metric-value">{value or 0}</div>
</div>
"""
                st.markdown(
                    card_html,
                    unsafe_allow_html=True
                )
    
        st.write("")

        # Dashboard content

        left, right = st.columns([1.5, 1])

        # Recent Appointments

        with left:

            st.markdown(
                '<div class="section-title">'
                'Recent Appointments'
                '</div>',
                unsafe_allow_html=True
            )

            appointments_response = (
                db.table("appointment")
                .select(
                    "appointment_id, appointment_date, status, "
                    "patient(name), doctor(name)"
                )
                .order("appointment_date", desc=True)
                .limit(5)
                .execute()
            )

            appointments = []

            for item in appointments_response.data:

                appointments.append({
                    "Patient": item["patient"]["name"],
                    "Doctor": item["doctor"]["name"],
                    "Date": item["appointment_date"],
                    "Status": item["status"]
                })

            st.dataframe(
                pd.DataFrame(appointments),
                use_container_width=True,
                hide_index=True
            )

        # Appointment Overview

        with right:

            st.markdown(
                '<div class="section-title">'
                'Appointment Overview'
                '</div>',
                unsafe_allow_html=True
            )

            all_appointments = (
                db.table("appointment")
                .select("status")
                .execute()
            )

            status_data = pd.DataFrame(
                all_appointments.data
            )

            if not status_data.empty:

                status_counts = (
                    status_data["status"]
                    .value_counts()
                    .reset_index()
                )

                status_counts.columns = [
                    "Status",
                    "Appointments"
                ]

                st.bar_chart(
                    status_counts.set_index("Status"),
                    use_container_width=True
                )

            else:

                st.info("No appointments available.")

        st.divider()

        st.caption(
            "Hospital Management System | Live Database Dashboard"
        )

    except Exception as e:

        st.error(
            f"Unable to load dashboard data: {e}"
        )


# =========================================================
# PATIENT MANAGEMENT
# =========================================================

elif page == "Patient Management":

    st.markdown(
        '<div class="main-title">Patient Management</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Manage hospital patients and their information."
    )

    # Add Patient Button

    if st.button("➕ Add New Patient", type="primary"):

        st.session_state.show_patient_form = not (
            st.session_state.get(
                "show_patient_form",
                False
            )
        )

    # Add Patient Form

    if st.session_state.get("show_patient_form", False):

        st.subheader("Register New Patient")

        # Keep the checkbox outside the form so the date picker
        # appears immediately when the checkbox is selected.
        has_dob = st.checkbox("Add Date of Birth")

        with st.form("patient_form"):

            name = st.text_input("Patient Name")

            national_id = st.text_input("National ID")

            if has_dob:
                date_of_birth = st.date_input(
                    "Date of Birth",
                    value=date.today(),
                    min_value=date(1900, 1, 1),
                    max_value=date.today(),
                    format="YYYY-MM-DD"
                )
            else:
                date_of_birth = None

            phone = st.text_input("Phone Number")

            address = st.text_area("Address")

            submitted = st.form_submit_button(
                "Save Patient"
            )

            if submitted:

                if not name.strip() or not national_id.strip():

                    st.error(
                        "Patient Name and National ID are required."
                    )

                else:

                    try:

                        # Check duplicate National ID

                        existing = (
                            db.table("patient")
                            .select("patient_id")
                            .eq(
                                "national_id",
                                national_id.strip()
                            )
                            .execute()
                        )

                        if existing.data:

                            st.error(
                                "This National ID already exists."
                            )

                        else:

                            # Prepare patient data

                            new_patient = {
                                "name": name.strip(),
                                "national_id": national_id.strip(),
                                "date_of_birth": (
                                    date_of_birth.isoformat()
                                    if date_of_birth else None
                                ),
                                "phone": phone.strip() or None,
                                "address": address.strip() or None
                            }
                            

                            # Insert patient into Supabase

                            db.table("patient").insert(
                                new_patient
                            ).execute()

                            st.success(
                                "Patient added successfully!"
                            )

                            st.session_state.show_patient_form = False

                            st.rerun()

                    except Exception as e:

                        st.error(
                            f"Unable to add patient: {e}"
                        )

    st.divider()

    # Patient List

    st.subheader("Patient List")

    search = st.text_input(
        "🔍 Search by Patient Name or National ID",
        placeholder="Enter patient name or National ID..."
    )

    try:

        # Retrieve patients from Supabase

        response = (
            db.table("patient")
            .select(
                "patient_id, name, national_id, "
                "date_of_birth, phone, address"
            )
            .order("patient_id")
            .execute()
        )

        patients_df = pd.DataFrame(
            response.data
        )

        # Search patients

        if not patients_df.empty and search:

            patients_df = patients_df[
                patients_df["name"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                patients_df["national_id"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if patients_df.empty:

            st.info("No patients found.")

        else:

            # Display user-friendly column names

            patients_df = patients_df.rename(
                columns={
                    "patient_id": "Patient ID",
                    "name": "Patient Name",
                    "national_id": "National ID",
                    "date_of_birth": "Date of Birth",
                    "phone": "Phone",
                    "address": "Address"
                }
            )

            st.dataframe(
                patients_df,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            f"Total patients displayed: {len(patients_df)}"
        )

    except Exception as e:

        st.error(
            f"Unable to load patients: {e}"
        )


# =========================================================
# Doctor Management
# =========================================================

# Doctor Management
elif page == "Doctor Management":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Doctor Management</div>',
        unsafe_allow_html=True
    )

    st.write("View and search hospital doctors.")

    try:
        response = (
            db.table("doctor")
            .select(
                "doctor_id, name, specialty, license_no, "
                "department(department_name)"
            )
            .order("doctor_id")
            .execute()
        )

        doctors = []

        for item in response.data:
            department = item.get("department")

            if isinstance(department, list):
                department_name = (
                    department[0]["department_name"]
                    if department else ""
                )
            else:
                department_name = (
                    department.get("department_name", "")
                    if department else ""
                )

            doctors.append({
                "Doctor ID": item["doctor_id"],
                "Doctor Name": item["name"],
                "Specialty": item["specialty"],
                "License Number": item["license_no"],
                "Department": department_name
            })

        doctors_df = pd.DataFrame(doctors)

        st.divider()

        st.subheader("Doctor List")

        search = st.text_input(
            "🔍 Search by Doctor Name, Specialty or License Number",
            placeholder="Enter search term..."
        )

        if search and not doctors_df.empty:
            mask = doctors_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            doctors_df = doctors_df[mask]

        st.dataframe(
            doctors_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total doctors displayed: {len(doctors_df)}"
        )

    except Exception as e:
        st.error(f"Unable to load doctor data: {e}")
# =========================================================
# Nurse Management
# =========================================================

elif page == "Nurse Management":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Nurse Management</div>',
        unsafe_allow_html=True
    )

    st.write("View and search hospital nurses.")

    try:
        response = (
            db.table("nurse")
            .select(
                "nurse_id, name, contact_no, "
                "department(department_name)"
            )
            .order("nurse_id")
            .execute()
        )

        nurses = []

        for item in response.data:
            department = item.get("department")

            if isinstance(department, list):
                department_name = (
                    department[0]["department_name"]
                    if department else ""
                )
            else:
                department_name = (
                    department.get("department_name", "")
                    if department else ""
                )

            nurses.append({
                "Nurse ID": item["nurse_id"],
                "Nurse Name": item["name"],
                "Contact Number": item["contact_no"],
                "Department": department_name
            })

        nurses_df = pd.DataFrame(nurses)

        st.divider()
        st.subheader("Nurse List")

        search = st.text_input(
            "🔍 Search by Nurse Name or Department",
            placeholder="Enter search term..."
        )

        if search and not nurses_df.empty:
            mask = nurses_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            nurses_df = nurses_df[mask]

        st.dataframe(
            nurses_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total nurses displayed: {len(nurses_df)}"
        )

    except Exception as e:
        st.error(f"Unable to load nurse data: {e}")
# =========================================================
# Appointment Management
# =========================================================

elif page == "Appointment Management":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Appointment Management</div>',
        unsafe_allow_html=True
    )
    st.write("Schedule, reschedule, cancel, and view hospital appointments.")

    # Load patients and doctors for the dropdown lists.
    try:
        patient_response = (
            db.table("patient")
            .select("patient_id, name")
            .order("name")
            .execute()
        )
        doctor_response = (
            db.table("doctor")
            .select("doctor_id, name, specialty")
            .order("name")
            .execute()
        )

        patients = patient_response.data or []
        doctors = doctor_response.data or []

        patient_options = {int(row["patient_id"]): row["name"] for row in patients}
        doctor_options = {
            int(row["doctor_id"]): (
                f"{row['name']} ({row.get('specialty') or 'Doctor'})"
            )
            for row in doctors
        }

        # ----------------------------
        # Schedule a new appointment
        # ----------------------------
        st.subheader("Schedule Appointment")

        if not patient_options or not doctor_options:
            st.info("Add at least one patient and one doctor before scheduling an appointment.")
        else:
            with st.form("schedule_appointment_form"):
                selected_patient = st.selectbox(
                    "Patient", options=list(patient_options.keys()),
                    format_func=lambda value: patient_options[value]
                )
                selected_doctor = st.selectbox(
                    "Doctor", options=list(doctor_options.keys()),
                    format_func=lambda value: doctor_options[value]
                )
                appointment_date = st.date_input(
                    "Appointment Date", value=date.today(),
                    min_value=date.today(), format="YYYY-MM-DD",
                    key="new_appointment_date"
                )
                appointment_time = st.time_input(
                    "Appointment Time", value=time(9, 0),
                    key="new_appointment_time"
                )
                schedule_submitted = st.form_submit_button(
                    "Schedule Appointment", type="primary"
                )

            if schedule_submitted:
                try:
                    # Prevent an active appointment for the same doctor at the same date/time.
                    conflict_response = (
                        db.table("appointment")
                        .select("appointment_id, status")
                        .eq("doctor_id", selected_doctor)
                        .eq("appointment_date", appointment_date.isoformat())
                        .eq("appointment_time", appointment_time.isoformat())
                        .execute()
                    )
                    active_conflicts = [
                        row for row in (conflict_response.data or [])
                        if str(row.get("status", "")).lower() not in ("cancelled", "canceled")
                    ]

                    if active_conflicts:
                        st.error("This doctor already has an appointment at the selected date and time.")
                    else:
                        new_appointment = {
                            "patient_id": selected_patient,
                            "doctor_id": selected_doctor,
                            "appointment_date": appointment_date.isoformat(),
                            "appointment_time": appointment_time.isoformat(),
                            "status": "Scheduled"
                        }
                        db.table("appointment").insert(new_appointment).execute()
                        st.success("Appointment scheduled successfully!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Unable to schedule appointment: {e}")

        st.divider()

        # Retrieve appointments for display and appointment actions.
        appointment_response = (
            db.table("appointment")
            .select(
                "appointment_id, patient_id, doctor_id, appointment_date, "
                "appointment_time, status, patient(name), doctor(name)"
            )
            .order("appointment_date", desc=True)
            .execute()
        )
        appointment_rows = appointment_response.data or []

        appointment_display = []
        appointment_lookup = {}
        for item in appointment_rows:
            patient_data = item.get("patient")
            doctor_data = item.get("doctor")
            if isinstance(patient_data, list):
                patient_data = patient_data[0] if patient_data else {}
            if isinstance(doctor_data, list):
                doctor_data = doctor_data[0] if doctor_data else {}
            patient_name = (patient_data or {}).get("name", "")
            doctor_name = (doctor_data or {}).get("name", "")
            appointment_id = int(item["appointment_id"])
            appointment_lookup[appointment_id] = item
            appointment_display.append({
                "Appointment ID": appointment_id,
                "Patient": patient_name,
                "Doctor": doctor_name,
                "Date": item.get("appointment_date"),
                "Time": item.get("appointment_time"),
                "Status": item.get("status")
            })

        appointments_df = pd.DataFrame(appointment_display)

        # ----------------------------
        # Reschedule an appointment
        # ----------------------------
        st.subheader("Reschedule Appointment")
        reschedulable_ids = [
            appointment_id for appointment_id, row in appointment_lookup.items()
            if str(row.get("status", "")).lower() not in ("cancelled", "canceled", "completed")
        ]

        if not reschedulable_ids:
            st.info("There are no appointments available to reschedule.")
        else:
            def appointment_label(appointment_id):
                row = appointment_lookup[appointment_id]
                patient_data = row.get("patient")
                doctor_data = row.get("doctor")
                if isinstance(patient_data, list):
                    patient_data = patient_data[0] if patient_data else {}
                if isinstance(doctor_data, list):
                    doctor_data = doctor_data[0] if doctor_data else {}
                p_name = (patient_data or {}).get("name", "Patient")
                d_name = (doctor_data or {}).get("name", "Doctor")
                return f"#{appointment_id} - {p_name} with {d_name} ({row.get('appointment_date')})"

            selected_reschedule_id = st.selectbox(
                "Select appointment to reschedule",
                options=reschedulable_ids,
                format_func=appointment_label,
                key="reschedule_appointment_id"
            )
            selected_row = appointment_lookup[selected_reschedule_id]
            try:
                current_date = date.fromisoformat(str(selected_row["appointment_date"])[:10])
            except (ValueError, TypeError):
                current_date = date.today()
            try:
                current_time = time.fromisoformat(str(selected_row["appointment_time"]))
            except (ValueError, TypeError):
                current_time = time(9, 0)

            with st.form("reschedule_appointment_form"):
                new_date = st.date_input(
                    "New Appointment Date", value=max(current_date, date.today()),
                    min_value=date.today(), format="YYYY-MM-DD",
                    key="reschedule_new_date"
                )
                new_time = st.time_input(
                    "New Appointment Time", value=current_time,
                    key="reschedule_new_time"
                )
                reschedule_submitted = st.form_submit_button("Save Rescheduled Appointment")

            if reschedule_submitted:
                try:
                    conflict_response = (
                        db.table("appointment")
                        .select("appointment_id, status")
                        .eq("doctor_id", selected_row["doctor_id"])
                        .eq("appointment_date", new_date.isoformat())
                        .eq("appointment_time", new_time.isoformat())
                        .execute()
                    )
                    active_conflicts = [
                        row for row in (conflict_response.data or [])
                        if int(row["appointment_id"]) != selected_reschedule_id
                        and str(row.get("status", "")).lower() not in ("cancelled", "canceled")
                    ]
                    if active_conflicts:
                        st.error("This doctor already has an appointment at the selected date and time.")
                    else:
                        db.table("appointment").update({
                            "appointment_date": new_date.isoformat(),
                            "appointment_time": new_time.isoformat()
                        }).eq("appointment_id", selected_reschedule_id).execute()
                        st.success("Appointment rescheduled successfully!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Unable to reschedule appointment: {e}")

        st.divider()

        # ----------------------------
        # Cancel an appointment
        # ----------------------------
        st.subheader("Cancel Appointment")
        cancellable_ids = [
            appointment_id for appointment_id, row in appointment_lookup.items()
            if str(row.get("status", "")).lower() not in ("cancelled", "canceled", "completed")
        ]
        if not cancellable_ids:
            st.info("There are no appointments available to cancel.")
        else:
            with st.form("cancel_appointment_form"):
                selected_cancel_id = st.selectbox(
                    "Select appointment to cancel",
                    options=cancellable_ids,
                    format_func=appointment_label,
                    key="cancel_appointment_id"
                )
                confirm_cancel = st.checkbox("I confirm that this appointment should be cancelled.")
                cancel_submitted = st.form_submit_button("Cancel Appointment")

            if cancel_submitted:
                if not confirm_cancel:
                    st.warning("Please confirm cancellation first.")
                else:
                    try:
                        db.table("appointment").update({
                            "status": "Cancelled"
                        }).eq("appointment_id", selected_cancel_id).execute()
                        st.success("Appointment cancelled. The record has been retained in the database.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Unable to cancel appointment: {e}")

        st.divider()
        st.subheader("Appointment List")
        search = st.text_input(
            "🔍 Search by Patient, Doctor or Status",
            placeholder="Enter search term...",
            key="appointment_search"
        )
        if search and not appointments_df.empty:
            mask = appointments_df.astype(str).apply(
                lambda column: column.str.contains(search, case=False, na=False)
            ).any(axis=1)
            appointments_df = appointments_df[mask]

        if appointments_df.empty:
            st.info("No appointments found.")
        else:
            st.dataframe(
                appointments_df,
                use_container_width=True,
                hide_index=True
            )
        st.caption(f"Total appointments displayed: {len(appointments_df)}")

    except Exception as e:
        st.error(f"Unable to load appointment management data: {e}")
# =========================================================
# Medical Management
# =========================================================      

elif page == "Medical Records":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Medical Records</div>',
        unsafe_allow_html=True
    )

    st.write("View and search patient medical records.")

    try:
        response = (
            db.table("medical_record")
            .select(
                "record_id, diagnosis, notes, patient(name), doctor(name)"
            )
            .order("record_id")
            .execute()
        )

        records = []

        for item in response.data:
            patient = item.get("patient")
            doctor = item.get("doctor")

            if isinstance(patient, list):
                patient_name = patient[0]["name"] if patient else ""
            else:
                patient_name = patient.get("name", "") if patient else ""

            if isinstance(doctor, list):
                doctor_name = doctor[0]["name"] if doctor else ""
            else:
                doctor_name = doctor.get("name", "") if doctor else ""

            records.append({
                "Record ID": item["record_id"],
                "Patient": patient_name,
                "Doctor": doctor_name,
                "Diagnosis": item["diagnosis"],
                "Notes": item["notes"]
            })

        records_df = pd.DataFrame(records)

        st.divider()
        st.subheader("Medical Records List")

        search = st.text_input(
            "🔍 Search by Patient, Doctor or Diagnosis",
            placeholder="Enter search term..."
        )

        if search and not records_df.empty:
            mask = records_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            records_df = records_df[mask]

        st.dataframe(
            records_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total records displayed: {len(records_df)}"
        )

    except Exception as e:
        st.error(f"Unable to load medical records: {e}")
# =========================================================
# Laboratory
# =========================================================

elif page == "Laboratory":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Laboratory Services</div>',
        unsafe_allow_html=True
    )

    st.write("View and search laboratory test results.")

    try:
        response = (
            db.table("laboratory")
            .select(
                "lab_id, test_type, test_date, result, "
                "medical_record(record_id, patient(name))"
            )
            .order("test_date", desc=True)
            .execute()
        )

        lab_records = []

        for item in response.data:
            medical_record = item.get("medical_record")

            if isinstance(medical_record, list):
                medical_record = medical_record[0] if medical_record else {}

            medical_record = medical_record or {}
            patient = medical_record.get("patient")

            if isinstance(patient, list):
                patient_name = patient[0]["name"] if patient else ""
            else:
                patient_name = patient.get("name", "") if patient else ""

            lab_records.append({
                "Lab ID": item["lab_id"],
                "Patient": patient_name,
                "Test Type": item["test_type"],
                "Test Date": item["test_date"],
                "Result": item["result"]
            })

        lab_df = pd.DataFrame(lab_records)

        st.divider()
        st.subheader("Laboratory Records")

        search = st.text_input(
            "🔍 Search by Patient or Test Type",
            placeholder="Enter search term..."
        )

        if search and not lab_df.empty:
            mask = lab_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            lab_df = lab_df[mask]

        st.dataframe(
            lab_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total records displayed: {len(lab_df)}")

    except Exception as e:
        st.error(f"Unable to load laboratory data: {e}")
# =========================================================
# Prescriptions
# =========================================================

elif page == "Prescriptions":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Prescription Management</div>',
        unsafe_allow_html=True
    )

    st.write("View and search patient prescriptions.")

    try:
        response = (
            db.table("prescription")
            .select(
                "prescription_id, medication, dosage, duration, "
                "medical_record(record_id, patient(name))"
            )
            .order("prescription_id")
            .execute()
        )

        prescription_records = []

        for item in response.data:
            medical_record = item.get("medical_record")

            if isinstance(medical_record, list):
                medical_record = medical_record[0] if medical_record else {}

            medical_record = medical_record or {}
            patient = medical_record.get("patient")

            if isinstance(patient, list):
                patient_name = patient[0]["name"] if patient else ""
            else:
                patient_name = patient.get("name", "") if patient else ""

            prescription_records.append({
                "Prescription ID": item["prescription_id"],
                "Patient": patient_name,
                "Medication": item["medication"],
                "Dosage": item["dosage"],
                "Duration": item["duration"]
            })

        prescriptions_df = pd.DataFrame(prescription_records)

        st.divider()
        st.subheader("Prescription List")

        search = st.text_input(
            "🔍 Search by Patient or Medication",
            placeholder="Enter search term..."
        )

        if search and not prescriptions_df.empty:
            mask = prescriptions_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            prescriptions_df = prescriptions_df[mask]

        st.dataframe(
            prescriptions_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total prescriptions displayed: {len(prescriptions_df)}"
        )

    except Exception as e:
        st.error(f"Unable to load prescription data: {e}")
# =========================================================
# Billing & Payments
# =========================================================

elif page == "Billing & Payments":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Billing & Payments</div>',
        unsafe_allow_html=True
    )

    st.write("View hospital invoices and payment records.")

    try:
        # Retrieve invoices
        billing_response = (
            db.table("billing")
            .select(
                "invoice_id, total_amount, payment_status, "
                "insurance, patient(name), appointment_id"
            )
            .order("invoice_id")
            .execute()
        )

        invoices = []

        for item in billing_response.data:

            patient = item.get("patient")

            if isinstance(patient, list):
                patient_name = patient[0]["name"] if patient else ""
            else:
                patient_name = patient.get("name", "") if patient else ""

            invoices.append({
                "Invoice ID": item["invoice_id"],
                "Patient": patient_name,
                "Appointment ID": item["appointment_id"],
                "Total Amount": item["total_amount"],
                "Payment Status": item["payment_status"],
                "Insurance": item["insurance"]
            })

        billing_df = pd.DataFrame(invoices)

        st.subheader("Invoices")

        st.dataframe(
            billing_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total invoices: {len(billing_df)}")

        st.divider()

        # Retrieve payments
        st.subheader("Payment Records")

        payment_response = (
            db.table("payment")
            .select(
                "payment_id, payment_date, payment_amount, "
                "payment_method, status, invoice_id"
            )
            .order("payment_id")
            .execute()
        )

        payments_df = pd.DataFrame(payment_response.data)

        st.dataframe(
            payments_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total payments: {len(payments_df)}")

    except Exception as e:
        st.error(f"Unable to load billing data: {e}")
# =========================================================
# Notifications
# =========================================================

elif page == "Notifications":

    db = st.session_state.auth_client

    st.markdown(
        '<div class="main-title">Notification Management</div>',
        unsafe_allow_html=True
    )

    st.write("View hospital notifications.")

    try:
        response = (
            db.table("notification")
            .select(
                "notification_id, notification_type, message, "
                "notification_date, status, patient(name)"
            )
            .order("notification_date", desc=True)
            .execute()
        )

        notifications = []

        for item in response.data:

            patient = item.get("patient")

            if isinstance(patient, list):
                patient_name = patient[0]["name"] if patient else ""
            else:
                patient_name = patient.get("name", "") if patient else ""

            notifications.append({
                "Notification ID": item["notification_id"],
                "Patient": patient_name,
                "Type": item["notification_type"],
                "Message": item["message"],
                "Date": item["notification_date"],
                "Status": item["status"]
            })

        notifications_df = pd.DataFrame(notifications)

        st.divider()
        st.subheader("Notification List")

        search = st.text_input(
            "🔍 Search by Patient, Type or Status",
            placeholder="Enter search term..."
        )

        if search and not notifications_df.empty:

            mask = notifications_df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            notifications_df = notifications_df[mask]

        st.dataframe(
            notifications_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total notifications displayed: {len(notifications_df)}"
        )

    except Exception as e:
        st.error(f"Unable to load notifications: {e}")
# =========================================================
# AI Assistance
# =========================================================   
elif page == "AI Assistance":

    st.title("🤖 AI Assistance")
    st.write("View AI assistance requests and responses.")

    try:
        response = (
            db.table("ai_assistance")
            .select("ai_id, request_type, response, request_date, patient(name)")
            .order("request_date", desc=True)
            .execute()
        )

        df = pd.DataFrame(response.data)

        if not df.empty:

            df["patient_name"] = df["patient"].apply(
                lambda x: x.get("name") if x else "N/A"
            )

            df = df.drop(columns=["patient"])

            df = df.rename(columns={
                "ai_id": "Request ID",
                "request_type": "Request Type",
                "response": "AI Response",
                "request_date": "Request Date",
                "patient_name": "Patient"
            })

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.metric("Total AI Requests", len(df))

        else:
            st.info("No AI assistance records found.")

    except Exception as e:
        st.error(f"Unable to load AI assistance records: {e}")
# =========================================================
# User Management
# =========================================================   
elif page == "User Management":

    st.title("👥 User Management")

    if st.session_state.user_profile["role_id"] != 1:

        st.warning(
            "Access denied. Only Admin users can access User Management."
        )

    else:

        st.write("View registered system users and their roles.")

        try:
            response = (
                db.table("system_user")
                .select(
                    "user_id, username, account_status, role_id, role(role_name)"
                )
                .order("user_id")
                .execute()
            )

            df = pd.DataFrame(response.data)

            if not df.empty:

                df["role_name"] = df["role"].apply(
                    lambda x: x.get("role_name") if x else "N/A"
                )

                df = df.drop(columns=["role"])

                df = df.rename(columns={
                    "user_id": "User ID",
                    "username": "Username",
                    "account_status": "Account Status",
                    "role_id": "Role ID",
                    "role_name": "Role"
                })

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                st.metric("Total System Users", len(df))

            else:
                st.info("No system users found.")

        except Exception as e:
            st.error(f"Unable to load system users: {e}")
else:

    st.markdown(
        f'<div class="main-title">{page}</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.info(
        f"The {page} module will be implemented "
        "in the next development stage."
    )
