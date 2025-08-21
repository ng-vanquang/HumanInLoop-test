"""
Streamlit Interface for Multi-agent Human-in-the-Loop Pipeline
==============================================================
This creates a web interface for the multi-agent pipeline with human approval gates.
"""

import streamlit as st
from dataclasses import dataclass
from typing import Optional, Tuple
import json
import random

# Import the existing pipeline functions
from HumanInLoopFn import (
    researcher_agent, writer_agent, reviewer_agent, finalizer_agent,
    apply_revision, ResearchNotes, Draft, Review, Final
)

def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'pipeline_stage' not in st.session_state:
        st.session_state.pipeline_stage = 'input'
    if 'topic' not in st.session_state:
        st.session_state.topic = ''
    if 'notes' not in st.session_state:
        st.session_state.notes = None
    if 'current_draft' not in st.session_state:
        st.session_state.current_draft = None
    if 'auto_review' not in st.session_state:
        st.session_state.auto_review = None
    if 'round_count' not in st.session_state:
        st.session_state.round_count = 0
    if 'max_rounds' not in st.session_state:
        st.session_state.max_rounds = 3
    if 'final_output' not in st.session_state:
        st.session_state.final_output = None
    if 'revision_comments' not in st.session_state:
        st.session_state.revision_comments = ''

def reset_pipeline():
    """Reset the pipeline to start over."""
    st.session_state.pipeline_stage = 'input'
    st.session_state.topic = ''
    st.session_state.notes = None
    st.session_state.current_draft = None
    st.session_state.auto_review = None
    st.session_state.round_count = 0
    st.session_state.final_output = None
    st.session_state.revision_comments = ''

def start_pipeline(topic: str):
    """Start the multi-agent pipeline."""
    st.session_state.topic = topic
    
    # Step 1: Research
    with st.spinner("🔍 Researcher agent is gathering insights..."):
        st.session_state.notes = researcher_agent(topic)
    
    # Step 2: Write initial draft
    with st.spinner("✍️ Writer agent is creating initial draft..."):
        st.session_state.current_draft = writer_agent(topic, st.session_state.notes)
    
    # Step 3: Auto-review
    with st.spinner("🔍 Reviewer agent is analyzing the draft..."):
        st.session_state.auto_review = reviewer_agent(st.session_state.current_draft)
    
    # Apply auto-revision if needed
    if st.session_state.auto_review.verdict == "revise":
        with st.spinner("📝 Applying automatic revisions..."):
            st.session_state.current_draft = apply_revision(
                st.session_state.current_draft, 
                st.session_state.auto_review.comments, 
                topic
            )
    
    st.session_state.pipeline_stage = 'human_review'

def handle_human_approval():
    """Handle human approval and finalize the document."""
    with st.spinner("✨ Finalizer agent is polishing the document..."):
        final_doc = finalizer_agent(st.session_state.current_draft)
        st.session_state.final_output = final_doc.text
    
    st.session_state.pipeline_stage = 'completed'

def handle_human_revision(comments: str):
    """Handle human revision request."""
    st.session_state.round_count += 1
    
    if st.session_state.round_count >= st.session_state.max_rounds:
        st.warning(f"Maximum rounds ({st.session_state.max_rounds}) reached. Proceeding to finalization.")
        handle_human_approval()
        return
    
    with st.spinner("📝 Applying your revision suggestions..."):
        st.session_state.current_draft = apply_revision(
            st.session_state.current_draft, 
            comments, 
            st.session_state.topic
        )
    
    st.session_state.revision_comments = ''
    st.rerun()

def main():
    st.set_page_config(
        page_title="Human-in-the-Loop Multi-Agent Pipeline",
        page_icon="🤖",
        layout="wide"
    )
    
    initialize_session_state()
    
    st.title("🤖 Human-in-the-Loop Multi-Agent Pipeline")
    st.markdown("---")
    
    # Sidebar for pipeline control
    with st.sidebar:
        st.header("Pipeline Control")
        
        if st.button("🔄 Start New Pipeline", type="secondary"):
            reset_pipeline()
            st.rerun()
        
        st.markdown("### Pipeline Stages")
        stages = {
            'input': '📝 Topic Input',
            'human_review': '👤 Human Review',
            'completed': '✅ Completed'
        }
        
        for stage, label in stages.items():
            if st.session_state.pipeline_stage == stage:
                st.markdown(f"**{label}** ← Current")
            else:
                st.markdown(f"{label}")
        
        if st.session_state.round_count > 0:
            st.markdown(f"**Revision Round:** {st.session_state.round_count}/{st.session_state.max_rounds}")
    
    # Main content area
    if st.session_state.pipeline_stage == 'input':
        st.header("📝 Enter Your Topic")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            topic_input = st.text_input(
                "What topic would you like the agents to research and write about?",
                placeholder="e.g., 'The impact of AI on modern healthcare'",
                value=st.session_state.topic
            )
        
        with col2:
            max_rounds = st.number_input(
                "Max Revision Rounds",
                min_value=1,
                max_value=10,
                value=3,
                help="Maximum number of human revision rounds"
            )
            st.session_state.max_rounds = max_rounds
        
        if st.button("🚀 Start Pipeline", type="primary", disabled=not topic_input.strip()):
            start_pipeline(topic_input.strip())
            st.rerun()
    
    elif st.session_state.pipeline_stage == 'human_review':
        st.header("👤 Human Review Required")
        
        # Show research notes
        with st.expander("🔍 Research Notes", expanded=False):
            if st.session_state.notes:
                st.text(st.session_state.notes.bullets)
        
        # Show auto-review results
        if st.session_state.auto_review:
            with st.expander("🤖 Auto-Review Results", expanded=False):
                st.write(f"**Verdict:** {st.session_state.auto_review.verdict}")
                st.write(f"**Comments:** {st.session_state.auto_review.comments}")
        
        # Show current draft
        st.subheader("📄 Current Draft")
        st.markdown("---")
        
        if st.session_state.current_draft:
            # Display the draft in a nice format
            draft_container = st.container()
            with draft_container:
                st.markdown(st.session_state.current_draft.text)
        
        st.markdown("---")
        
        # Human decision section
        st.subheader("🎯 Your Decision")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✅ Approve", type="primary", use_container_width=True):
                handle_human_approval()
                st.rerun()
        
        with col2:
            if st.button("📝 Request Revision", type="secondary", use_container_width=True):
                st.session_state.show_revision_form = True
                st.rerun()
        
        # Revision form
        if getattr(st.session_state, 'show_revision_form', False):
            st.markdown("### 📝 Revision Comments")
            revision_comments = st.text_area(
                "Please provide specific, actionable feedback for revision:",
                placeholder="e.g., 'Add more examples in the implementation section' or 'Expand on the risks and mitigation strategies'",
                height=100,
                value=st.session_state.revision_comments
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Submit Revision", type="primary", disabled=not revision_comments.strip()):
                    st.session_state.show_revision_form = False
                    handle_human_revision(revision_comments.strip())
            
            with col2:
                if st.button("Cancel"):
                    st.session_state.show_revision_form = False
                    st.rerun()
    
    elif st.session_state.pipeline_stage == 'completed':
        st.header("✅ Pipeline Completed!")
        
        st.success("The multi-agent pipeline has successfully completed!")
        
        # Show final output
        st.subheader("📄 Final Document")
        st.markdown("---")
        
        if st.session_state.final_output:
            st.markdown(st.session_state.final_output)
        
        st.markdown("---")
        
        # Download option
        if st.session_state.final_output:
            st.download_button(
                label="📥 Download Final Document",
                data=st.session_state.final_output,
                file_name=f"{st.session_state.topic.replace(' ', '_')}_final.txt",
                mime="text/plain"
            )
        
        # Statistics
        with st.expander("📊 Pipeline Statistics", expanded=False):
            st.write(f"**Topic:** {st.session_state.topic}")
            st.write(f"**Revision Rounds:** {st.session_state.round_count}")
            st.write(f"**Auto-Review Verdict:** {st.session_state.auto_review.verdict if st.session_state.auto_review else 'N/A'}")

if __name__ == "__main__":
    main()
