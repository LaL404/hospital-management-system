import streamlit as st
import pandas as pd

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
