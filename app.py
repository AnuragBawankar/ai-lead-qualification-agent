import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import json
import os

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    st.error("OPENAI_API_KEY not found in .env file")
    st.stop()

# OpenAI Client
client = OpenAI(api_key=api_key)

# Page Configuration
st.set_page_config(
    page_title="AI Lead Qualification Agent",
    page_icon="🎯",
    layout="centered"
)

# Header
st.title("🎯 AI Lead Qualification Agent")
st.markdown(
    """
Analyze incoming leads using AI and determine whether they are:

- 🔥 HOT
- 🌡️ WARM
- ❄️ COLD

Receive an AI-generated score, summary, and recommendation.
"""
)

# Input Fields
name = st.text_input("Lead Name")

company = st.text_input("Company")

industry = st.text_input("Industry")

budget = st.text_input("Budget")

requirements = st.text_area(
    "Requirements",
    height=150,
    placeholder="Describe the lead's requirements..."
)

# Analyze Button
if st.button("Analyze Lead"):

    if not requirements:
        st.warning("Please enter lead requirements.")
        st.stop()

    with st.spinner("Analyzing Lead..."):

        prompt = f"""
You are an expert B2B Sales Qualification Specialist.

Analyze the lead below.

Lead Information:

Name: {name}
Company: {company}
Industry: {industry}
Budget: {budget}
Requirements: {requirements}

Scoring Guidelines:

HOT:
- Strong budget
- Clear business problem
- Ready to buy
- High intent

WARM:
- Moderate budget
- Needs follow-up
- Some buying intent

COLD:
- Low budget
- Unclear requirements
- Early research stage

Return ONLY valid JSON.

{{
    "score": 85,
    "category": "HOT",
    "summary": "Short lead summary",
    "recommendation": "Recommended next action"
}}
"""

        try:

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "system",
                        "content": "You are a lead qualification expert."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            result = json.loads(
                response.choices[0].message.content
            )

            score = int(result["score"])
            category = result["category"].upper()

            st.success("✅ Lead Analysis Complete")

            # Lead Score
            st.subheader("📊 Lead Score")

            st.progress(score / 100)

            if score >= 80:
                st.success(f"🔥 {score}/100 - High Quality Lead")

            elif score >= 50:
                st.warning(f"🌡️ {score}/100 - Medium Quality Lead")

            else:
                st.error(f"❄️ {score}/100 - Low Quality Lead")

            # Category
            st.subheader("🏷️ Category")

            if category == "HOT":
                st.success(f"🔥 {category}")

            elif category == "WARM":
                st.warning(f"🌡️ {category}")

            else:
                st.error(f"❄️ {category}")

            # Summary
            st.subheader("📝 Summary")
            st.write(result["summary"])

            # Recommendation
            st.subheader("💡 Recommendation")
            st.write(result["recommendation"])

        except Exception as e:
            st.error(f"Error: {str(e)}")