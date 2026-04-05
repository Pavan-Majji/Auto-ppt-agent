import streamlit as st
import time
import os
from api import generate_presentation

st.set_page_config(
    page_title="Auto PPT Agent",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Gamma-like styling
st.markdown("""
<style>
    /* Global styling */
    .stApp {
        background-color: #0d0e15;
        color: #ffffff;
    }
    
    /* Headers with gradient text */
    h1 {
        background: -webkit-linear-gradient(45deg, #ba68c8, #03a9f4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-family: 'Inter', sans-serif;
    }
    
    /* Cards and container */
    div.st-emotion-cache-1r6slb0, div.st-emotion-cache-16txtl3 {
        background: rgba(20, 21, 28, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    div.stButton > button {
        background: linear-gradient(45deg, #9c27b0, #673ab7);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(156, 39, 176, 0.4);
    }
    
    /* Custom inputs */
    .stTextArea > div > div > textarea {
        background-color: rgba(255, 255, 255, 0.05);
        color: white;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

col_hero1, col_hero2 = st.columns([1, 6])
with col_hero1:
    st.markdown("<h1 style='font-size: 3rem;'>✨</h1>", unsafe_allow_html=True)
with col_hero2:
    st.title("Auto PPT Agent")
    st.markdown("<p style='font-size: 1.2rem; color: #aab4be;'>Generate professional PowerPoint presentations using Agentic AI. Just type your ideas.</p>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main layout
main_card = st.container()

with st.sidebar:
    st.header("⚙️ Agent Settings")
    template = st.selectbox(
        "Visual Template",
        ["auto", "modern_minimal", "startup_pitch", "education_visual", "dark_tech", "corporate_professional", "academic_clean"],
        help="Choose a design template or let AI auto-select"
    )
    enrich = st.toggle("AI Content Enrichment", value=True, help="Enhance slides with min. 5 points of AI-generated content")
    
    st.divider()
    st.markdown("### 📚 Processing Models")
    st.info("🤖 **LLM Priority:**\n1. HuggingFace\n2. Ollama (local)\n*(Other models kept in code comments for alternatives)*\n\n✨ Content generation strictly aligns with Gamma-like formatting.")

with main_card:
    with st.form(key="generation_form", clear_on_submit=False):
        col1, col2 = st.columns([3, 1])
    
        with col1:
            prompt = st.text_area(
                "📝 Enter Presentation Topic or Outline",
                "Create a highly visual, 7-slide deck on Large Language Models",
                height=120,
                help="Describe the topic, audience, and key points for your presentation"
            )

    with col2:
        slides = st.slider("📊 Expected Slides", 3, 15, 7, help="Number of slides to generate")
        
        st.caption(f"📐 **Template:** {template.replace('_', ' ').title()}")
        st.caption(f"🤖 **Enrichment:** {'Enabled' if enrich else 'Disabled'}")

        st.markdown("<br>", unsafe_allow_html=True)
        submit_col1, submit_col2, submit_col3 = st.columns([1, 2, 1])
        
        with submit_col2:
            submitted = st.form_submit_button("🚀 Generate Magic", use_container_width=True)
    
    if submitted:

            status_placeholder = st.empty()
            progress_bar = st.progress(0)

            for i in range(100):
                time.sleep(0.015)
                progress_bar.progress(i + 1)

            status_placeholder.info("🔄 Agent is structuring and gathering visual content...")

            result = generate_presentation(
                prompt, 
                num_slides=slides,
                template=None if template == "auto" else template,
                enrich_content=enrich
            )

            progress_bar.empty()

            if result["success"]:
                status_placeholder.success(f"✅ Awesome! Generated {result['num_slides']} structured slides in {result['duration_s']:.1f}s", icon="✨")
                
                # Display result metrics
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                with metric_col1:
                    st.metric("Total Slides", result['num_slides'])
                with metric_col2:
                    st.metric("Template Applied", result['template'].replace('_', ' ').title())
                with metric_col3:
                    st.metric("Generation Time", f"{result['duration_s']:.1f}s")
                with metric_col4:
                    st.metric("Agent Steps", result['steps'])
            else:
                status_placeholder.error(f"❌ Generation failed: {result.get('error', 'Unknown error')}")
                if result.get("errors"):
                    with st.expander("📋 Error Details"):
                        for err in result["errors"]:
                            st.error(err)
                st.stop()

            # Output logic
            output_dir = "output/generated_ppt"
            if os.path.exists(output_dir):
                files = os.listdir(output_dir)
                if files:
                    latest = sorted(files)[-1]
                    file_path = os.path.join(output_dir, latest)

                    st.markdown("<br>", unsafe_allow_html=True)
                    with open(file_path, "rb") as f:
                        st.download_button(
                            "⬇️ Download .PPTX File",
                            f,
                            file_name=latest,
                            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                            use_container_width=True,
                            key="download_btn"
                        )
                    st.balloons()
                else:
                    st.error("No presentation found in output folder.")
            else:
                st.error("Output directory not found.")