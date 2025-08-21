# Human-in-the-Loop Multi-Agent Pipeline with Streamlit

This project provides a web interface for a multi-agent pipeline that includes human approval gates using Streamlit.

## Features

- **Multi-Agent Pipeline**: Researcher → Writer → Reviewer → Human Review → Finalizer
- **Human-in-the-Loop**: Interactive web interface for approving or requesting revisions
- **Session Management**: Maintains state throughout the pipeline process
- **Visual Progress**: Clear indication of pipeline stages and revision rounds

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Streamlit Web Interface

1. Start the Streamlit app:
```bash
streamlit run streamlit_app.py
```

2. Open your browser to the URL shown (typically `http://localhost:8501`)

3. Enter your topic and click "Start Pipeline"

4. Review the generated draft and choose to either:
   - **Approve**: Proceed to final document generation
   - **Request Revision**: Provide specific feedback for improvements

### Running the Original CLI Version

You can still run the original command-line version:
```bash
python HumanInLoopFn.py "Your topic here"
```

## Pipeline Stages

1. **Research**: Agent gathers insights about the topic
2. **Writing**: Agent creates initial draft based on research
3. **Auto-Review**: Agent reviews and potentially revises the draft
4. **Human Review**: You decide whether to approve or request revisions
5. **Finalization**: Agent applies final polish to the approved draft

## Interface Features

- **Topic Input**: Enter any topic for research and writing
- **Draft Display**: View the current draft with proper formatting
- **Approve/Revise Buttons**: Clear action buttons for human decisions
- **Revision Comments**: Text area for providing specific feedback
- **Progress Tracking**: Sidebar showing current stage and revision count
- **Download**: Save the final document as a text file
- **Pipeline Reset**: Start over with a new topic anytime

## Customization

- Adjust `max_rounds` to change the maximum number of revision cycles
- Modify the `fake_llm_response` function in `HumanInLoopFn.py` to customize agent behaviors
- Replace simulated responses with real LLM calls for production use

@Code by ngvanquang