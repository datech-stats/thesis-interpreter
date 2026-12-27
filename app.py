import streamlit as st
from google import genai

st.set_page_config(page_title="Thesis Results Interpreter", page_icon="📊")
st.title("📊 Thesis Results Interpreter")
st.write("Paste your table. Get a thesis-ready paragraph for Chapter 4.")
st.caption("By DaTech Stats - First table free on WhatsApp")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

MASTER = "You are a statistical editor for a thesis. ONLY use numbers in the table. Never invent numbers. If missing write [missing]. Do not claim causality for cross-sectional/DHS. Past tense, academic tone."

TEMPLATES = {
    "Chi-Square": "Interpret in 4 sentences. 1 Percentages highest vs lowest. 2 Report chi-square(df, N) and p. 3 Significant at p<0.05? 4 Meaning, no causality. Then APA line.",
    "Logistic Regression": "Interpret in 4 sentences. 1 Outcome and reference. 2 AOR, 95% CI, p. 3 % higher/lower odds. 4 Non-significant if CI includes 1. Say times higher odds.",
    "Rates with CI (DHS)": "Interpret in 3 sentences. 1 Overall rate with CI. 2 Compare subgroups, CI overlap. 3 No significance claim if CIs overlap.",
    "t-test / ANOVA": "Interpret in 4 sentences. Means (SD) first, then t/F and p, which group higher, effect size if given.",
    "Correlation": "Interpret in 3 sentences. r and p, strength weak/moderate/strong, direction, no causation."
}

test_type = st.selectbox("1. What type of table is this?", list(TEMPLATES.keys()))
table = st.text_area("2. Paste your table here", height=200)

if st.button("Interpret My Table", type="primary"):
    if not table.strip():
        st.warning("Paste a table first")
    else:
        with st.spinner("Writing your paragraph..."):
            prompt = MASTER + "\n\n" + TEMPLATES[test_type] + "\n\nTable:\n" + table
            try:
                response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                result = response.text
                st.success("Copy this into your thesis:")
                st.write(result)
                st.download_button("Download", result, "interpretation.txt")
            except Exception as e:
                st.error(f"Google error: {e}")
