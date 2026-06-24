import cohere
import streamlit as st
import os
import random
import pandas as pd
import plotly.graph_objects as go
from dotenv import load_dotenv
from datetime import datetime
from fpdf import FPDF

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Startup Idea Generator",
    page_icon="🚀",
    layout="wide"
)

# =========================================================
# CUSTOM STYLING
# =========================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(to right, #F8FAFC, #EEF2FF);
}

/* Header */

.main-title {
    font-size: 64px;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(90deg, #2563EB, #7C3AED, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-top: 15px;
}

.sub-title {
    text-align: center;
    color: #6B7280;
    font-size: 22px;
    margin-bottom: 40px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: white;
    border-right: 1px solid #E5E7EB;
}

/* Buttons */

.stButton button {
    background: linear-gradient(90deg, #2563EB, #7C3AED);
    color: white;
    border: none;
    border-radius: 14px;
    height: 52px;
    font-size: 18px;
    font-weight: bold;
    width: 100%;
}

/* Footer */

.footer {
    text-align: center;
    color: #6B7280;
    margin-top: 50px;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# LOAD ENV VARIABLES
# =========================================================

load_dotenv()

api_key = os.getenv("CO_KEY")

if not api_key:
    st.error("Please add CO_KEY inside your .env file")
    st.stop()

# =========================================================
# COHERE CLIENT
# =========================================================

co = cohere.Client(api_key)

# =========================================================
# FORMAT RESPONSE
# =========================================================

def format_response(text):

    sections = {}

    current_section = None

    headings = [
        "Startup Name",
        "Tagline",
        "Problem Solved",
        "AI Solution",
        "Key Features",
        "Revenue Model",
        "Target Audience",
        "Marketing Strategy",
        "Future Expansion"
    ]

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        if not line:
            continue

        clean_line = line.replace("**", "").strip()

        matched = False

        for heading in headings:

            if clean_line.lower().startswith(heading.lower()):

                current_section = heading

                content = clean_line.replace(
                    heading,
                    ""
                ).replace(
                    ":",
                    ""
                ).strip()

                sections[current_section] = content

                matched = True
                break

        if not matched and current_section:

            sections[current_section] += "\n" + clean_line

    return sections

# =========================================================
# GENERATE STARTUP IDEA
# =========================================================

def generate_idea(industry, creativity):

    prompt = f"""
    Generate a PROFESSIONAL AI startup idea for the {industry} industry.

    FORMAT STRICTLY:

    Startup Name:
    Tagline:
    Problem Solved:
    AI Solution:
    Key Features:
    Revenue Model:
    Target Audience:
    Marketing Strategy:
    Future Expansion:

    Use bullet points where needed.
    Make the output clean, modern, and investor-ready.
    """

    response = co.chat(
        model="command-a-03-2025",
        message=prompt,
        temperature=creativity,
        max_tokens=900
    )

    return response.text

# =========================================================
# PDF GENERATOR
# =========================================================

def generate_pdf(content):

    pdf = FPDF()

    pdf.add_page()

    pdf.set_font("Arial", size=12)

    for line in content.split("\n"):

        clean_line = line.encode(
            "latin-1",
            "ignore"
        ).decode("latin-1")

        pdf.multi_cell(0, 10, clean_line)

    filename = (
        f"startup_report_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    pdf.output(filename)

    return filename

# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🚀 AI Startup Idea Generator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Generate Investor-Ready Startup Ideas using Cohere AI</div>',
    unsafe_allow_html=True
)

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("⚙️ Startup Settings")

    industries = [
        "Artificial Intelligence",
        "Healthcare",
        "Finance",
        "Education",
        "Cybersecurity",
        "Agriculture",
        "Travel",
        "Fitness",
        "E-Commerce",
        "Real Estate",
        "Robotics",
        "Blockchain",
        "Cloud Computing",
        "Gaming",
        "Marketing",
        "Entertainment",
        "Food Delivery",
        "Climate Tech",
        "SaaS",
        "IoT"
    ]

    industry_input = st.selectbox(
        "🏭 Select Industry",
        industries
    )

    num_input = st.slider(
        "📌 Number of Ideas",
        min_value=1,
        max_value=5,
        value=2
    )

    creativity_input = st.slider(
        "🎨 Creativity Level",
        min_value=0.1,
        max_value=1.0,
        value=0.7
    )

    st.markdown("---")

    generate_button = st.button(
        "🚀 Generate Startup Ideas"
    )

# =========================================================
# GENERATE IDEAS
# =========================================================

if generate_button:

    progress = st.progress(0)

    full_report = ""

    for i in range(num_input):

        with st.spinner("Generating startup idea..."):

            startup_text = generate_idea(
                industry_input,
                creativity_input
            )

            sections = format_response(startup_text)

            startup_name = sections.get(
                "Startup Name",
                "AI Startup"
            )

            tagline = sections.get(
                "Tagline",
                "Future-ready innovation powered by AI."
            )

            # =================================================
            # CLEAN STREAMLIT CARD
            # =================================================

            st.divider()

            container = st.container(border=True)

            with container:

                st.title(f"🚀 {startup_name}")

                st.caption(tagline)

                # =============================================
                # PROFESSIONAL SECTIONS
                # =============================================

                for key, value in sections.items():

                    if key in ["Startup Name", "Tagline"]:
                        continue

                    with st.expander(
                        f"📌 {key}",
                        expanded=True
                    ):

                        lines = value.split("\n")

                        for line in lines:

                            line = line.strip()

                            if not line:
                                continue

                            # Bullet Points
                            if line.startswith("-"):

                                st.markdown(
                                    f"- {line.replace('-', '').strip()}"
                                )

                            else:

                                st.write(line)

                st.write("")

                # =============================================
                # BEAUTIFUL METRICS
                # =============================================

                revenue = random.randint(
                    10000,
                    150000
                )

                users = random.randint(
                    1000,
                    50000
                )

                growth = random.randint(
                    20,
                    95
                )

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        label="💰 Revenue",
                        value=f"${revenue:,}"
                    )

                with col2:
                    st.metric(
                        label="👥 Users",
                        value=f"{users:,}"
                    )

                with col3:
                    st.metric(
                        label="📈 Growth",
                        value=f"{growth}%"
                    )

                # =============================================
                # MODERN GROWTH CHART
                # =============================================

                months = [
                    "Jan",
                    "Feb",
                    "Mar",
                    "Apr",
                    "May",
                    "Jun"
                ]

                growth_data = [
                    revenue * 0.3,
                    revenue * 0.5,
                    revenue * 0.7,
                    revenue * 0.9,
                    revenue * 1.2,
                    revenue * 1.5
                ]

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=months,
                        y=growth_data,
                        mode="lines+markers",
                        name="Growth"
                    )
                )

                fig.update_layout(
                    title="📊 Predicted Revenue Growth",
                    template="plotly_white",
                    height=400
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            full_report += startup_text + "\n\n"

            progress.progress(
                (i + 1) / num_input
            )

    # =====================================================
    # HISTORY TABLE
    # =====================================================

    history = pd.DataFrame({
        "Industry": [industry_input],
        "Ideas Generated": [num_input],
        "Creativity": [creativity_input],
        "Generated At": [
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ]
    })

    st.subheader("📜 Generation History")

    st.dataframe(
        history,
        use_container_width=True
    )

    # =====================================================
    # PDF DOWNLOAD
    # =====================================================

    pdf_file = generate_pdf(full_report)

    with open(pdf_file, "rb") as file:

        st.download_button(
            label="📥 Download Startup Report PDF",
            data=file,
            file_name=pdf_file,
            mime="application/pdf"
        )

    st.success(
        "✅ Startup ideas generated successfully!"
    )

# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="footer">
        Built with ❤️ using Streamlit + Cohere AI + Plotly
    </div>
    """,
    unsafe_allow_html=True
)