import streamlit as st
import pandas as pd
from supabase import create_client

url = st.secrets.get("SUPABASE_URL", "")
key = st.secrets.get("SUPABASE_KEY", "")

@st.cache_resource
def init_supabase():
    return create_client(url, key)

supabase = init_supabase()

# Page configuration
st.set_page_config(
    page_title="Hospital Management System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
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

# Authentication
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

            if not username or not password:
                st.error("Please enter your username and password.")

            else:
                try:
                    # Convert username to its internal Auth identifier
                    login_email = f"{username.strip().lower()}@hms.com"

              # Create a separate client for this Streamlit session
auth_client = create_client(url, key)

auth_response = auth_client.auth.sign_in_with_password({
    "email": login_email,
    "password": password
})

auth_user_id = str(auth_response.user.id)

# Retrieve the user's own system account
profile = (
    auth_client.table("system_user")
    .select("user_id, username, role_id, account_status")
    .eq("auth_user_id", auth_user_id)
    .single()
    .execute()
)

if profile.data["account_status"] != "Active":
    auth_client.auth.sign_out()
    st.error("Your account is inactive.")

else:
    st.session_state.authenticated = True
    st.session_state.auth_client = auth_client
    st.session_state.user_profile = profile.data
    st.rerun()

                    auth_user_id = str(auth_response.user.id)

                    # Retrieve the user's own system account
                    profile = (
                        supabase.table("system_user")
                        .select("user_id, username, role_id, account_status")
                        .eq("auth_user_id", auth_user_id)
                        .single()
                        .execute()
                    )

                    if profile.data["account_status"] != "Active":
                        supabase.auth.sign_out()
                        st.error("Your account is inactive.")

                    else:
                        st.session_state.authenticated = True
                        st.session_state.user_profile = profile.data
                        st.rerun()

                except Exception:
                    st.error("Invalid username or password.")

    st.stop()
# Sidebar
with st.sidebar:
    st.markdown("## 🏥 HMS")
    st.caption("Hospital Management System")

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

    st.caption("Hospital Management System")
    st.caption("Academic Project")


# Main dashboard
if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Hospital Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Welcome to the Hospital Management System</div>',
        unsafe_allow_html=True
    )

    st.write("")

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        ("Total Patients", "10", "👥"),
        ("Total Doctors", "10", "👨‍⚕️"),
        ("Total Nurses", "10", "🩺"),
        ("Total Appointments", "10", "📅")
    ]

    for col, (title, value, icon) in zip(
        [col1, col2, col3, col4], metrics
    ):
        with col:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">{icon} {title}</div>
                    <div class="metric-value">{value}</div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Dashboard content
    left, right = st.columns([1.5, 1])

    with left:
        st.markdown(
            '<div class="section-title">Recent Appointments</div>',
            unsafe_allow_html=True
        )

        appointments = pd.DataFrame({
            "Patient": [
                "Mona Abdullah",
                "Faisal Salem",
                "Noura Ibrahim",
                "Khalid Saad",
                "Reem Adel"
            ],
            "Doctor": [
                "Dr. Mona Salem",
                "Dr. Faisal Ibrahim",
                "Dr. Reem Abdullah",
                "Dr. Khalid Saad",
                "Dr. Noura Adel"
            ],
            "Status": [
                "Scheduled",
                "Scheduled",
                "Scheduled",
                "Scheduled",
                "Scheduled"
            ]
        })

        st.dataframe(
            appointments,
            use_container_width=True,
            hide_index=True
        )

    with right:
        st.markdown(
            '<div class="section-title">Appointment Overview</div>',
            unsafe_allow_html=True
        )

        status_data = pd.DataFrame({
            "Status": ["Completed", "Scheduled", "Cancelled"],
            "Appointments": [3, 6, 1]
        })

        st.bar_chart(
            status_data.set_index("Status"),
            use_container_width=True
        )

    st.divider()

    st.caption(
        "Hospital Management System | Dashboard Preview"
    )


# Patient Management
elif page == "Patient Management":

    st.markdown(
        '<div class="main-title">Patient Management</div>',
        unsafe_allow_html=True
    )

    st.write("Manage hospital patients and their information.")

    # Initialize sample patient data
    if "patients" not in st.session_state:
        st.session_state.patients = [
            {"Patient ID": 1, "Name": "Ahmed Ali", "National ID": ""},
            {"Patient ID": 2, "Name": "Sara Hassan", "National ID": ""},
            {"Patient ID": 3, "Name": "Omar Khalid", "National ID": ""},
            {"Patient ID": 4, "Name": "Mona Abdullah", "National ID": ""},
            {"Patient ID": 5, "Name": "Faisal Salem", "National ID": ""},
            {"Patient ID": 6, "Name": "Noura Ibrahim", "National ID": ""},
            {"Patient ID": 7, "Name": "Khalid Saad", "National ID": ""},
            {"Patient ID": 8, "Name": "Reem Adel", "National ID": ""},
            {"Patient ID": 9, "Name": "Yousef Majed", "National ID": ""},
            {"Patient ID": 10, "Name": "Lina Fahad", "National ID": ""}
        ]

    # Add Patient button
    if st.button("➕ Add New Patient", type="primary"):
        st.session_state.show_patient_form = True

    # Add Patient form
    if st.session_state.get("show_patient_form", False):

        st.subheader("Register New Patient")

        with st.form("patient_form"):

            name = st.text_input("Patient Name")
            national_id = st.text_input("National ID")
            date_of_birth = st.date_input(
                "Date of Birth",
                value=None
            )
            phone = st.text_input("Phone Number")
            address = st.text_area("Address")

            submitted = st.form_submit_button("Save Patient")

            if submitted:

                if not name or not national_id:
                    st.error("Patient Name and National ID are required.")

                elif any(
                    p["National ID"] == national_id
                    for p in st.session_state.patients
                ):
                    st.error("This National ID already exists.")

                else:
                    new_patient = {
                        "Patient ID": max(
                            p["Patient ID"]
                            for p in st.session_state.patients
                        ) + 1,
                        "Name": name,
                        "National ID": national_id,
                        "Date of Birth": str(date_of_birth),
                        "Phone": phone,
                        "Address": address
                    }

                    st.session_state.patients.append(new_patient)
                    st.session_state.show_patient_form = False

                    st.success("Patient added successfully!")
                    st.rerun()

    st.divider()

    # Search patients
    st.subheader("Patient List")

    search = st.text_input(
        "🔍 Search by Patient Name or National ID",
        placeholder="Enter patient name or National ID..."
    )

    patients_df = pd.DataFrame(st.session_state.patients)

    if search:
        patients_df = patients_df[
            patients_df["Name"].str.contains(
                search, case=False, na=False
            )
            |
            patients_df["National ID"].str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(
        patients_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total patients displayed: {len(patients_df)}"
    )


# Other modules - temporary placeholders
else:
    st.markdown(
        f'<div class="main-title">{page}</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.info(
        f"The {page} module will be implemented in the next development stage."
    )
