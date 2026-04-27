Launch the AI Governance Assistant — an interactive, multi-phase agent that guides you through a structured AI governance risk assessment.

Run the following command in your terminal to start the session:

```bash
python3 governance_assistant.py
```

The agent will:
1. **Phase 1** – Interview you about your AI service (feature description, industry, use cases, data inputs, users, autonomy level).
2. **Phase 2** – Automatically analyze the gathered context for bias, privacy risks, security vulnerabilities, and regulatory gaps.
3. **Phase 3** – Deliver a prioritized report with technical mitigations, process governance steps, transparency guidance, and an incident response protocol.

After the report you will be asked whether you are satisfied. Answering **no** restarts the full assessment from Phase 1.

> **Setup (first time only)**
> ```bash
> pip install -r requirements.txt
> ```
> Requires `ANTHROPIC_API_KEY` to be set in your environment.
