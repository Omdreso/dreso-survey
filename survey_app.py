"""
Streamlit Survey App - Domain Expert Question Review
Interactive web app for reviewing 290 questions from MMLU-PRO dataset

Deploy to Streamlit Cloud for easy sharing with colleagues
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from pathlib import Path
import time


# Page configuration
st.set_page_config(
    page_title="Domain Expert Survey - Drees & Sommer",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration
QUESTIONS_CSV = "data/categorized/mmlu_pro_by_service.csv"
RESPONSES_DIR = "survey_responses"
PROGRESS_FILE = "survey_progress.json"

DOMAINS = [
    "BP - Building Performance",
    "CM - Construction Management",
    "EngC - Engineering Consulting",
    "INFRA - Infrastructure",
    "IDS - Integrated Design",
    "PM - Project Management",
    "REC - Real Estate Consulting",
    "UX - User Experience",
    "Other (specify below)"
]

# Ensure directories exist
Path(RESPONSES_DIR).mkdir(exist_ok=True)


# ============================================================================
# DATA LOADING & MANAGEMENT
# ============================================================================

@st.cache_data
def load_questions():
    """Load questions from CSV"""
    if not os.path.exists(QUESTIONS_CSV):
        st.error(f"Questions file not found: {QUESTIONS_CSV}")
        st.stop()

    df = pd.read_csv(QUESTIONS_CSV)
    return df


def load_progress(reviewer_name):
    """Load progress for a specific reviewer"""
    progress_file = os.path.join(RESPONSES_DIR, f"{reviewer_name}_progress.json")

    if os.path.exists(progress_file):
        try:
            with open(progress_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_progress(reviewer_name, progress_data):
    """Save progress for a specific reviewer"""
    progress_file = os.path.join(RESPONSES_DIR, f"{reviewer_name}_progress.json")

    with open(progress_file, 'w') as f:
        json.dump(progress_data, f, indent=2)


def save_response(reviewer_name, question_id, response_data):
    """Save a single question response"""
    # Load existing responses
    progress = load_progress(reviewer_name)

    if 'responses' not in progress:
        progress['responses'] = {}

    # Add timestamp
    response_data['timestamp'] = datetime.now().isoformat()

    # Convert pandas/numpy types to native Python types for JSON serialization
    def convert_to_native(obj):
        """Convert numpy/pandas types to native Python types"""
        if hasattr(obj, 'item'):  # numpy/pandas scalar
            return obj.item()
        elif isinstance(obj, dict):
            return {k: convert_to_native(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_to_native(item) for item in obj]
        return obj

    response_data = convert_to_native(response_data)

    # Save response (convert question_id to native int)
    progress['responses'][str(question_id)] = response_data
    progress['last_question_id'] = int(question_id)  # Convert to native Python int
    progress['last_updated'] = datetime.now().isoformat()

    # Save to file
    save_progress(reviewer_name, progress)


def export_responses(reviewer_name):
    """Export all responses to CSV"""
    progress = load_progress(reviewer_name)

    if 'responses' not in progress or not progress['responses']:
        return None

    # Convert to DataFrame
    records = []
    for q_id, response in progress['responses'].items():
        record = {
            'reviewer_name': reviewer_name,
            'question_id': q_id,
            **response
        }
        records.append(record)

    df = pd.DataFrame(records)

    # Save to CSV
    output_file = os.path.join(RESPONSES_DIR, f"{reviewer_name}_responses.csv")
    df.to_csv(output_file, index=False, encoding='utf-8-sig')

    return output_file


def get_completion_stats(reviewer_name, total_questions):
    """Get completion statistics"""
    progress = load_progress(reviewer_name)

    if 'responses' not in progress:
        return 0, 0, 0

    completed = len(progress['responses'])
    percentage = (completed / total_questions) * 100 if total_questions > 0 else 0

    return completed, total_questions, percentage


# ============================================================================
# UI COMPONENTS
# ============================================================================

def show_welcome_screen():
    """Show welcome screen and get reviewer name"""

    st.title("🏢 Domain Expert Survey")
    st.subheader("Drees & Sommer - Question Relevance Review")

    st.markdown("""
    ### Welcome!

    This survey asks you to review **290 questions** from the MMLU-PRO dataset for relevance
    to Drees & Sommer services.

    **For each question, you'll provide:**
    - ✅ Relevance (Relevant / Not Relevant)
    - ⭐ Rating (1-5 scale, where 1=Low relevance, 5=High relevance)
    - 🏗️ Primary service domain
    - 📝 Custom domain (if applicable)

    **Key Features:**
    - 💾 **Auto-save**: Your progress is saved automatically
    - ⏸️ **Resume anytime**: Close and return later
    - 📊 **Progress tracking**: See how far you've come
    - 📱 **Mobile-friendly**: Works on any device

    **Estimated Time:** 3-4 hours total (work in sessions!)
    """)

    st.markdown("---")

    # Get reviewer name
    col1, col2 = st.columns([2, 1])

    with col1:
        reviewer_name = st.text_input(
            "Enter your name to begin:",
            placeholder="e.g., John Doe",
            help="This helps us track your progress and responses"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        start_button = st.button("🚀 Start Survey", use_container_width=True, type="primary")

    if start_button:
        if reviewer_name and reviewer_name.strip():
            st.session_state.reviewer_name = reviewer_name.strip()
            st.session_state.survey_started = True
            # Clear celebration flag for new/resuming reviewer
            if 'celebration_shown' in st.session_state:
                del st.session_state.celebration_shown
            st.rerun()
        else:
            st.error("Please enter your name to continue")

    # Show existing reviewers (for resuming)
    if os.path.exists(RESPONSES_DIR):
        progress_files = [f for f in os.listdir(RESPONSES_DIR) if f.endswith('_progress.json')]

        if progress_files:
            st.markdown("---")
            st.markdown("### 🔄 Resume Previous Session")

            reviewers = []
            for f in progress_files:
                name = f.replace('_progress.json', '')
                progress = load_progress(name)
                completed = len(progress.get('responses', {}))
                reviewers.append((name, completed))

            if reviewers:
                st.markdown("Previous reviewers:")
                for name, completed in reviewers:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.text(f"👤 {name} - {completed} questions completed")
                    with col2:
                        if st.button("Resume", key=f"resume_{name}"):
                            st.session_state.reviewer_name = name
                            st.session_state.survey_started = True
                            # Clear celebration flag for resuming reviewer
                            if 'celebration_shown' in st.session_state:
                                del st.session_state.celebration_shown
                            st.rerun()


def show_survey_interface(df):
    """Show main survey interface"""

    reviewer_name = st.session_state.reviewer_name

    # Get completion stats
    completed, total, percentage = get_completion_stats(reviewer_name, len(df))

    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 Reviewer: {reviewer_name}")
        st.markdown("---")

        # Progress
        st.markdown("### 📊 Progress")
        st.progress(percentage / 100)
        st.markdown(f"**{completed} / {total}** questions completed")
        st.markdown(f"**{percentage:.1f}%** complete")

        st.markdown("---")

        # Navigation
        st.markdown("### 🧭 Navigation")

        # Get current question index
        if 'current_question_idx' not in st.session_state:
            # Start from first unanswered question
            progress = load_progress(reviewer_name)
            answered_ids = set(map(int, progress.get('responses', {}).keys()))

            for idx, row in df.iterrows():
                if row['id'] not in answered_ids:
                    st.session_state.current_question_idx = idx
                    break
            else:
                st.session_state.current_question_idx = 0

        # Question selector
        question_options = [f"Q{row['id']} - {row['category']}" for _, row in df.iterrows()]

        selected = st.selectbox(
            "Jump to question:",
            range(len(df)),
            format_func=lambda x: question_options[x],
            index=st.session_state.current_question_idx
        )

        if selected != st.session_state.current_question_idx:
            st.session_state.current_question_idx = selected
            st.rerun()

        st.markdown("---")

        # Actions
        st.markdown("### 🔧 Actions")

        if st.button("💾 Export Responses", use_container_width=True):
            output_file = export_responses(reviewer_name)
            if output_file:
                st.success(f"Exported to: {output_file}")

                # Offer download
                with open(output_file, 'rb') as f:
                    st.download_button(
                        "📥 Download CSV",
                        f,
                        file_name=f"{reviewer_name}_responses.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            else:
                st.warning("No responses to export yet")

        if st.button("🔄 Restart Survey", use_container_width=True):
            if st.button("⚠️ Confirm Restart", use_container_width=True):
                st.session_state.current_question_idx = 0
                st.rerun()

        if st.button("🚪 Exit Survey", use_container_width=True):
            st.session_state.survey_started = False
            st.rerun()

        st.markdown("---")

        # Domain reference
        with st.expander("📚 Domain Reference"):
            st.markdown("""
            **BP** - Building Performance
            **CM** - Construction Management
            **EngC** - Engineering Consulting
            **INFRA** - Infrastructure
            **IDS** - Integrated Design
            **PM** - Project Management
            **REC** - Real Estate Consulting
            **UX** - User Experience
            """)

    # Main content
    current_idx = st.session_state.current_question_idx
    current_question = df.iloc[current_idx]

    # Header
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        st.markdown(f"## Question {current_idx + 1} of {len(df)}")

    with col2:
        section_num = (current_idx // 20) + 1
        st.markdown(f"**Section {section_num} of 15**")

    with col3:
        st.markdown(f"**ID: {current_question['id']}**")

    st.markdown("---")

    # Check if already answered
    progress = load_progress(reviewer_name)
    existing_response = progress.get('responses', {}).get(str(current_question['id']), {})

    if existing_response:
        st.info("✅ You've already answered this question. You can update your response below.")

    # Question display
    st.markdown("### 📝 Question")

    with st.container():
        st.markdown(f"**{current_question['question']}**")

        # Show options
        st.markdown("**Options:**")
        try:
            options = eval(current_question['options']) if isinstance(current_question['options'], str) else current_question['options']
            if isinstance(options, list):
                for i, option in enumerate(options):
                    st.markdown(f"  {chr(65+i)}. {option}")
        except:
            st.markdown(current_question['options'])

        # Show additional info
        with st.expander("ℹ️ Additional Information"):
            st.markdown(f"**Original Category:** {current_question['category']}")
            st.markdown(f"**Pre-assigned Service:** {current_question['service_category']}")
            if pd.notna(current_question.get('category_reasoning')):
                st.markdown(f"**Reasoning:** {current_question['category_reasoning']}")

    st.markdown("---")

    # Response form
    st.markdown("### ✍️ Your Review")

    col1, col2 = st.columns(2)

    with col1:
        relevance = st.radio(
            f"**Q{current_question['id']}: Is this question relevant to Drees & Sommer services?**",
            ["Relevant", "Not Relevant"],
            index=0 if existing_response.get('relevance') == 'Relevant' else
                  (1 if existing_response.get('relevance') == 'Not Relevant' else 0),
            key=f"relevance_{current_question['id']}"
        )

    with col2:
        rating = st.slider(
            f"**Q{current_question['id']}: Rate the relevance level**",
            min_value=1,
            max_value=5,
            value=existing_response.get('rating', 3),
            help="1 = Low relevance, 5 = High relevance",
            key=f"rating_{current_question['id']}"
        )
        st.markdown(f"**{'⭐' * rating}** ({rating}/5)")

    domain = st.selectbox(
        f"**Q{current_question['id']}: Select the primary Drees & Sommer service domain**",
        DOMAINS,
        index=DOMAINS.index(existing_response.get('domain', DOMAINS[0])) if existing_response.get('domain') in DOMAINS else 0,
        key=f"domain_{current_question['id']}"
    )

    custom_domain = ""
    if "Other" in domain:
        custom_domain = st.text_input(
            f"**Q{current_question['id']}: Please specify the domain**",
            value=existing_response.get('custom_domain', ''),
            key=f"custom_{current_question['id']}"
        )

    # Optional notes
    notes = st.text_area(
        "**Additional notes** (optional)",
        value=existing_response.get('notes', ''),
        placeholder="Any additional comments or observations...",
        key=f"notes_{current_question['id']}"
    )

    st.markdown("---")

    # Navigation buttons
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

    with col1:
        if current_idx > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                st.session_state.current_question_idx -= 1
                st.rerun()

    with col2:
        if st.button("⏭️ Skip", use_container_width=True):
            if current_idx < len(df) - 1:
                st.session_state.current_question_idx += 1
                st.rerun()

    with col3:
        if st.button("💾 Save", use_container_width=True, type="secondary"):
            # Save response
            response_data = {
                'question_text': current_question['question'],
                'options': str(current_question['options']),
                'original_category': current_question['category'],
                'original_service_category': current_question['service_category'],
                'relevance': relevance,
                'rating': rating,
                'domain': domain,
                'custom_domain': custom_domain,
                'notes': notes
            }

            save_response(reviewer_name, current_question['id'], response_data)

            # Check if this was the last question to complete
            new_completed, total, _ = get_completion_stats(reviewer_name, len(df))
            if new_completed == total and 'celebration_shown' not in st.session_state:
                st.session_state.celebration_shown = True

            st.success("✅ Response saved!")
            time.sleep(0.5)
            st.rerun()

    with col4:
        if st.button("💾➡️ Save & Next", use_container_width=True, type="primary"):
            # Save response
            response_data = {
                'question_text': current_question['question'],
                'options': str(current_question['options']),
                'original_category': current_question['category'],
                'original_service_category': current_question['service_category'],
                'relevance': relevance,
                'rating': rating,
                'domain': domain,
                'custom_domain': custom_domain,
                'notes': notes
            }

            save_response(reviewer_name, current_question['id'], response_data)

            # Check if this was the last question to complete
            new_completed, total, _ = get_completion_stats(reviewer_name, len(df))
            if new_completed == total and 'celebration_shown' not in st.session_state:
                st.session_state.celebration_shown = True

            # Move to next question
            if current_idx < len(df) - 1:
                st.session_state.current_question_idx += 1

            st.rerun()

    # Show completion message (only once!)
    if completed == total:
        # Only show balloons once when just completed
        if 'celebration_shown' not in st.session_state:
            st.session_state.celebration_shown = True
            st.balloons()

        st.success("🎉 Congratulations! You've completed all questions!")
        st.markdown("""
        ### Next Steps:
        1. Click "💾 Export Responses" in the sidebar to download your data
        2. Share the CSV file for analysis
        3. Thank you for your valuable input!
        """)


def show_admin_panel():
    """Show admin panel for viewing all responses"""

    st.title("🔧 Admin Panel")

    if not os.path.exists(RESPONSES_DIR):
        st.warning("No responses directory found")
        return

    # Get all response files
    response_files = [f for f in os.listdir(RESPONSES_DIR) if f.endswith('_responses.csv')]
    progress_files = [f for f in os.listdir(RESPONSES_DIR) if f.endswith('_progress.json')]

    st.markdown(f"### 📊 Survey Status")
    st.markdown(f"- Total reviewers: {len(progress_files)}")
    st.markdown(f"- Completed exports: {len(response_files)}")

    st.markdown("---")

    # Show individual progress
    st.markdown("### 👥 Reviewer Progress")

    df = load_questions()
    total_questions = len(df)

    for progress_file in progress_files:
        reviewer_name = progress_file.replace('_progress.json', '')
        completed, total, percentage = get_completion_stats(reviewer_name, total_questions)

        with st.expander(f"👤 {reviewer_name} - {completed}/{total} ({percentage:.1f}%)"):
            st.progress(percentage / 100)

            progress = load_progress(reviewer_name)
            if 'last_updated' in progress:
                st.markdown(f"**Last updated:** {progress['last_updated']}")

            # Download button
            response_file = os.path.join(RESPONSES_DIR, f"{reviewer_name}_responses.csv")
            if os.path.exists(response_file):
                with open(response_file, 'rb') as f:
                    st.download_button(
                        "📥 Download Responses",
                        f,
                        file_name=f"{reviewer_name}_responses.csv",
                        mime="text/csv"
                    )

    st.markdown("---")

    # Combine all responses
    if response_files:
        st.markdown("### 📥 Download All Responses")

        if st.button("Combine All Responses"):
            all_dfs = []
            for response_file in response_files:
                df_response = pd.read_csv(os.path.join(RESPONSES_DIR, response_file))
                all_dfs.append(df_response)

            combined_df = pd.concat(all_dfs, ignore_index=True)
            output_file = os.path.join(RESPONSES_DIR, "all_responses_combined.csv")
            combined_df.to_csv(output_file, index=False, encoding='utf-8-sig')

            st.success(f"Combined {len(response_files)} response files!")

            with open(output_file, 'rb') as f:
                st.download_button(
                    "📥 Download Combined CSV",
                    f,
                    file_name="all_responses_combined.csv",
                    mime="text/csv"
                )


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    """Main application logic"""

    # Initialize session state
    if 'survey_started' not in st.session_state:
        st.session_state.survey_started = False

    if 'reviewer_name' not in st.session_state:
        st.session_state.reviewer_name = None

    # Add admin mode toggle (hidden, access via URL parameter)
    query_params = st.query_params
    admin_mode = query_params.get("admin", [""])[0] == "true"

    if admin_mode:
        show_admin_panel()
        return

    # Load questions
    df = load_questions()

    # Show appropriate screen
    if not st.session_state.survey_started or not st.session_state.reviewer_name:
        show_welcome_screen()
    else:
        show_survey_interface(df)


if __name__ == "__main__":
    main()
