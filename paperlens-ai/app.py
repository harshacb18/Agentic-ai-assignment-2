"""PaperLens AI — application entry point and page router.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="PaperLens AI — Research Intelligence",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="expanded",
)

navigation = st.navigation(
    {
        "Research": [
            st.Page("pages/0_Dashboard.py", title="Dashboard", icon="🏠", default=True, url_path="dashboard"),
            st.Page("pages/1_Paper_Library.py", title="Paper Library", icon="📚", url_path="library"),
            st.Page("pages/2_Research_Assistant.py", title="Research Assistant", icon="💬", url_path="assistant"),
            st.Page("pages/3_Compare_Papers.py", title="Compare Papers", icon="⚖️", url_path="compare"),
        ],
        "Agents & verification": [
            st.Page("pages/4_Agent_Activity.py", title="Agent Activity", icon="🧭", url_path="activity"),
            st.Page("pages/5_Verification_Center.py", title="Verification Center", icon="✅", url_path="verification"),
            st.Page("pages/6_Human_Review.py", title="Human Review", icon="👤", url_path="review"),
        ],
        "Outputs": [
            st.Page("pages/7_Reports.py", title="Reports", icon="📄", url_path="reports"),
            st.Page("pages/8_Settings.py", title="Settings", icon="⚙️", url_path="settings"),
        ],
    }
)
navigation.run()
