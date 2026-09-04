import streamlit as st
from app.core.leakscan import check_breach
from app.core.aliashunter import search_alias
from app.core.anonymity import calculate_score

st.title("SpecterTrace Phase 2 🔍 Digital Footprint Intelligence Engine")

email = st.text_input("🔐 Target Email")
username = st.text_input("🧬 Target Alias")

if st.button("Run OSINT"):
    breaches = check_breach(email)
    aliases = search_alias(username)
    score = calculate_score(breaches or [], aliases or {}, [])

    st.subheader("📛 Breach Report")
    st.json(breaches)

    st.subheader("🌐 Alias Profile Presence")
    st.json(aliases)

    st.metric("🧠 Anonymity Score", f"{score}/100")