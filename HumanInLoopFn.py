"""
Multi-agent pipeline with Human-in-the-Loop (HITL) simulation
-----------------------------------------------------------------
- Agents: Researcher → Writer → Reviewer → (Human approval) → Finalizer
- Orchestrator loops until human approves or max rounds reached.

This version **does not use real LLMs**. Instead, it simulates LLM responses
so you can test the Human-in-the-Loop flow without external API calls.
"""
from __future__ import annotations
import sys
from dataclasses import dataclass
from typing import Optional, Tuple
import random

# ----------------------
# Simulated LLM factory
# ----------------------

def fake_llm_response(role: str, content: str) -> str:
    """Simulate LLM behavior with placeholder text."""
    if role == "researcher":
        return ("[INSIGHTS]\n"
                "- The topic is important in modern tech.\n"
                "- Several applications exist.\n"
                "[OPEN_QUESTIONS]\n"
                "- How will it scale?\n- What are the risks?")
    elif role == "writer":
        return (f"Introduction: This document introduces the topic '{content}'.\n\n"
                "Key Insights:\n- Insight A\n- Insight B\n\n"
                "Implementation: Some steps to consider...\n\n"
                "Risks: There are challenges to adoption.\n\n"
                "Conclusion: This is a promising direction.")
    elif role == "reviewer":
        verdict = random.choice(["approve", "revise"])
        return f'{{"verdict": "{verdict}", "comments": "Needs more detail on key points."}}'
    elif role == "reviser":
        return content + "\n[Revised with additional clarity and examples.]"
    elif role == "finalizer":
        return content + "\n[Final polish applied.]"
    else:
        return "[Placeholder response]"


# ----------------------
# Agent Definitions
# ----------------------

@dataclass
class ResearchNotes:
    bullets: str


def researcher_agent(topic: str) -> ResearchNotes:
    return ResearchNotes(bullets=fake_llm_response("researcher", topic))


@dataclass
class Draft:
    text: str


def writer_agent(topic: str, notes: ResearchNotes) -> Draft:
    return Draft(text=fake_llm_response("writer", topic))


@dataclass
class Review:
    verdict: str  # "approve" | "revise"
    comments: str


def reviewer_agent(draft: Draft) -> Review:
    import json
    res = fake_llm_response("reviewer", draft.text)
    data = json.loads(res)
    return Review(verdict=data.get("verdict", "revise"), comments=data.get("comments", ""))


# ----------------------
# Human-in-the-Loop Gate
# ----------------------

def human_gate(draft: Draft) -> Tuple[str, str]:
    print("\n================ HUMAN REVIEW ================")
    print("Here is the current draft:\n")
    print(draft.text)
    print("\n----------------------------------------------")
    while True:
        verdict = input("Approve draft? [a]pprove / [r]evise: ").strip().lower()
        if verdict in ("a", "approve"):
            return "approve", "Approved by human."
        if verdict in ("r", "revise"):
            comments = input("Enter revision comments (specific, actionable): ").strip()
            return "revise", comments if comments else "Please revise for clarity/accuracy."
        print("Please type 'a' or 'r'.")


# ----------------------
# Orchestrator
# ----------------------

def run_pipeline(topic: str, max_rounds: int = 3) -> str:
    # 1) Research
    notes = researcher_agent(topic)

    # 2) Write initial draft
    draft = writer_agent(topic, notes)

    # 3) Auto-review first
    auto_review = reviewer_agent(draft)
    print("\n[Auto-Reviewer] Verdict:", auto_review.verdict)
    print("[Auto-Reviewer] Comments:\n", auto_review.comments)

    if auto_review.verdict == "revise":
        draft = apply_revision(draft, auto_review.comments, topic)

    # 4) Human-in-the-loop approval loop
    round_idx = 1
    while round_idx <= max_rounds:
        verdict, human_comments = human_gate(draft)
        if verdict == "approve":
            break
        draft = apply_revision(draft, human_comments, topic)
        round_idx += 1

    # 5) Final polish
    final = finalizer_agent(draft)
    return final.text


def apply_revision(draft: Draft, review_comments: str, topic: Optional[str] = None) -> Draft:
    revised_text = fake_llm_response("reviser", draft.text + "\nComments: " + review_comments)
    return Draft(text=revised_text)


@dataclass
class Final:
    text: str


def finalizer_agent(draft: Draft) -> Final:
    final_text = fake_llm_response("finalizer", draft.text)
    return Final(text=final_text)


# ----------------------
# CLI Entrypoint
# ----------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python multi_agent_langchain_human_in_loop.py 'Your topic here'")
        sys.exit(1)
    topic = sys.argv[1]
    final_text = run_pipeline(topic, max_rounds=3)
    print("\n================ FINAL OUTPUT ================\n")
    print(final_text)
