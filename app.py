import streamlit as st
from google import genai

st.set_page_config(page_title="Thesis Results Interpreter", page_icon="📊")
st.title("📊 Thesis Results Interpreter")
st.write("Paste your table. Get a thesis-ready paragraph for Chapter 4.")
st.caption("By DaTech Stats - First table free on WhatsApp")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

MASTER = """
You are a statistical editor for a thesis.
ONLY use numbers provided in the table. Never invent N, p-values, CIs, or percentages.
If a number is missing, write [missing].
Do not claim causality if study is cross-sectional, survey, or DHS.
Report in past tense. Academic tone.
"""

TEMPLATES = {
    "Chi-Square": "Interpret in 4 sentences. 1: Percentages highest vs lowest. 2: Report chi-square(df, N=__) = __, p=__. 3: Significant at p<0.05? 4: Practical meaning, no causality. Then give APA line separately.",
    "Logistic Regression": "Interpret in 4 sentences. 1: Outcome and reference group. 2: Report AOR, 95% CI, p. 3: Convert AOR to % higher/lower odds. 4: Note non-significant if CI includes 1. Say 'times higher odds', never 'times more likely'.",
    "Rates with CI (DHS)": "Interpret in 3 sentences. 1: Overall rate with 95% CI. 2: Compare subgroups, note CI overlap. 3: Do not claim significant difference if CIs overlap and no p-value given.",
    "t-test / ANOVA": "Interpret in 4 sentences. Report means (SD) first. Then t(df)=__, p=__ OR F(df1,df2)=__, p=__. State which group is higher. Add effect size if provided, else [effect size missing].",
    "Correlation": "Interpret in 3 sentences. Report r(df)=__, p=__. Strength: .10 weak, .30 moderate, .50 strong. Direction positive/negative. No causation."
}

test_type = st.selectbox("1. What type of table is this?", list(TEMPLATES.keys()))
table = st.text_area("2. Paste your table here", height=200, placeholder="Urban 28.5% N=842\nRural 41.2% N=2156\nChi-square=41.73, df=1, p<0.001")

if st.button("Interpret My Table", type="primary"):
    if not table.strip():
        st.warning("Paste a table first")
    else:
        with st.spinner("Writing your paragraph..."):
            prompt = f"{MASTER}\n\n{TEMPLATES[test_type]}\n\nTable:\n{table}"
                        try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                result = response.text
            except Exception as e:
                st.error(f"Google error: {e}")
                st.stop()            
                st.success("Copy this into your thesis:")
            st.write(result)
            st.download_button("Download", result, "interpretation.txt")
