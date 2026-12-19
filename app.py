"""IoT network attack detector - Streamlit app on NF-BoT-IoT-v2.   Run:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="IoT Attack Detector", page_icon="🛡️", layout="wide")

import styles  # noqa: E402  (after set_page_config)

styles.inject_css()
pages = [
    st.Page("views/home.py", title="Home", icon="🏠", default=True),
    st.Page("views/detector.py", title="Detector", icon="🔍"),
    st.Page("views/models.py", title="Model results", icon="📊"),
]
st.navigation(pages).run()
