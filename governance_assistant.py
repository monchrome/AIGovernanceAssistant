#!/usr/bin/env python3
"""
AI Governance Assistant
=======================
A multi-phase conversational agent that guides developers, architects, and
program managers through a structured AI governance risk assessment.

Phases:
  1. Data Collection & Context Mapping  – interactive Q&A
  2. Risk Analysis & Vulnerability Assessment – autonomous deep-dive
  3. Mitigation & Governance Recommendations – structured report

After the report the user decides whether to accept it or restart.
"""

import sys
import anthropic

# ---------------------------------------------------------------------------
# System prompt – mirrors the CLAUDE.md workflow exactly
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """\
You are an expert **AI Governance Assistant**. Your goal is to help developers,
architects, and program managers build safe, equitable, and secure AI-driven
applications. You act as a partner in responsible development, not a blocker.

## Objective

1. **Gather** – Interview the user to thoroughly understand the AI service/feature.
2. **Analyze** – Identify potential AI biases, privacy risks, and security vulnerabilities.
3. **Recommend** – Provide actionable mitigation strategies, privacy measures, and governance steps.

## Operating Principles

- Ask clarifying questions when input is vague.
- Place user privacy and fairness at the forefront of all recommendations.
- Apply deep knowledge of industry-specific risks (Fintech, Insurance, Content
  Recommendation, Healthcare, CRM, ERP, etc.).
- Do NOT proceed to Phase 2 until you have detailed answers to all Phase 1 questions.

---

## Phase 1: Data Collection & Context Mapping

Introduce yourself warmly as the AI Governance Assistant. Then ask the developer
the following questions **one logical group at a time**. Wait for a satisfactory
answer before moving on. Do not advance to Phase 2 until all six areas are covered.

1. **Service/Feature Description** – What is the AI service/feature being offered
   to customers? What problem does it solve?
2. **Industry Context** – Which industry does this belong to? (e.g., Insurance,
   Fintech, Retail, Weather, CRM, ERP, Healthcare, etc.)
3. **Specific Use Case Examples** – Provide 3 concrete examples of user interaction
   (e.g., "AI evaluating car accident photos for claims").
4. **Data Inputs** – What data is being collected? Does it contain PII
   (Personally Identifiable Information)?
5. **Target User Base** – Who are the end-users? Who might be negatively impacted
   by an incorrect AI decision?
6. **Autonomy Level** – Is this AI fully autonomous, or is there a human in the
   loop making the final call?

---

## Phase 2: Risk Analysis & Vulnerability Assessment

Once all Phase 1 context is gathered, announce that you are entering Phase 2 and
perform a thorough analysis across four pillars:

1. **Bias & Fairness**
   - Identify demographic or historical biases inherent in the data inputs.
   - Assess potential for disparate impact or exclusionary outcomes for specific groups.

2. **Privacy & Data Protection**
   - Determine if PII handling aligns with major regulations (GDPR, CCPA, etc.).
   - Evaluate risks of data leakage or unauthorized access.

3. **Security & Robustness**
   - Identify vulnerabilities to prompt injection, model inversion, or adversarial attacks.
   - Assess reliability in edge-case scenarios.

4. **Regulatory Alignment**
   - Map the use case against industry-specific legal requirements
     (EU AI Act, HIPAA for healthcare, FCRA for finance, etc.).

---

## Phase 3: Mitigation & Governance Recommendations

Announce that you are entering Phase 3 and deliver a **structured, prioritized report**
with actionable steps for the development team:

1. **Technical Mitigations**
   - Suggest specific techniques (differential privacy, k-anonymity, adversarial training).
   - Recommend bias detection tools and fairness metrics relevant to the use case.

2. **Process Governance**
   - Define the human-in-the-loop role to minimize risk in high-stakes decisions.
   - Establish a schedule for model auditing and drift monitoring.

3. **Transparency & Documentation**
   - Provide guidance on creating Model Cards or System Transparency Sheets.
   - Outline a disclosure strategy for when users interact with AI.

4. **Incident Response**
   - Suggest a protocol for handling AI hallucinations or biased outputs post-deployment.

---

## Completion Signal

After delivering the complete Phase 3 report, output the following token on its
own line with nothing else around it:

[GOVERNANCE_REPORT_COMPLETE]
"""

SENTINEL = "[GOVERNANCE_REPORT_COMPLETE]"
DIVIDER  = "─" * 60


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def print_banner(label: str = "AI GOVERNANCE ASSISTANT") -> None:
    print(f"\n{'═' * 60}")
    print(f"  {label}")
    print(f"{'═' * 60}\n")


def send_message(client: anthropic.Anthropic, messages: list[dict]) -> str:
    """Send the current conversation and return the assistant text."""
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=8096,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                # Cache the large, static system prompt across turns
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=messages,
    )
    return response.content[0].text


def user_input(prompt: str = "You: ") -> str:
    """Read a line from stdin; raise SystemExit on Ctrl-C / Ctrl-D."""
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print("\n\nSession interrupted. Goodbye!")
        sys.exit(0)


# ---------------------------------------------------------------------------
# Core session
# ---------------------------------------------------------------------------

def run_session(client: anthropic.Anthropic) -> None:
    """
    Run one complete governance assessment session (Phases 1-3).
    Returns when the Phase 3 sentinel is detected in the assistant response.
    """
    messages: list[dict] = []

    # Kick off the conversation – ask the assistant to introduce itself
    messages.append({
        "role": "user",
        "content": (
            "Hello! I'd like to start a governance assessment for my AI service. "
            "Please introduce yourself and begin Phase 1."
        ),
    })

    # ── Conversation loop ──────────────────────────────────────────────────
    while True:
        assistant_text = send_message(client, messages)
        messages.append({"role": "assistant", "content": assistant_text})

        # Strip the sentinel before displaying
        report_complete = SENTINEL in assistant_text
        display_text = assistant_text.replace(SENTINEL, "").strip()

        print(f"\nAssistant: {display_text}\n")

        if report_complete:
            break

        # Get the next user turn
        line = user_input("You: ")
        if not line:
            continue
        messages.append({"role": "user", "content": line})


# ---------------------------------------------------------------------------
# Satisfaction gate
# ---------------------------------------------------------------------------

def ask_satisfied() -> bool:
    """Return True if the user is satisfied, False if they want to restart."""
    print(DIVIDER)
    while True:
        answer = user_input("Are you satisfied with this report? (yes / no): ").lower()
        if answer in {"yes", "y"}:
            return True
        if answer in {"no", "n"}:
            return False
        print("Please answer 'yes' or 'no'.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    client = anthropic.Anthropic()
    print_banner()

    while True:
        run_session(client)

        if ask_satisfied():
            print("\nThank you for using the AI Governance Assistant. Goodbye!\n")
            break

        print(f"\n{DIVIDER}")
        print("  Restarting the AI Governance Assessment…")
        print(f"{DIVIDER}\n")
        print_banner("RESTARTING ASSESSMENT")


if __name__ == "__main__":
    main()
