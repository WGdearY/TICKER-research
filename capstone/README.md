AI used: Antigravity (Claude) was used for the inherited Project 2 code generation and debugging; OpenAI Codex was used to set up the capstone integration skeleton, wire the optional DCF-implied NKE expected-return calculation, reconcile the two Project 1 DCF values, create the locked changed-input record, and complete Step 4b's AI Collaborator wiring.

The analysis and decision are the author's, and this is education, not investment advice.

# Capstone — NKE DCF + Meridian Allocation System

This capstone reuses Project 2 as a standalone Meridian Foundation allocation and signal application and documents its intended connection to the Project 1 NIKE (NKE) DCF. See [INTEGRATION.md](INTEGRATION.md) for the one shared-input mapping and its scope limitation.

## Run

From the `capstone` folder:

```bash
pip install -r requirements.txt
streamlit run app.py
```

No API keys are needed to run the base version.

## Included Base System

- `app.py` and `engine.py`: copied Project 2 Streamlit application and calculation engine.
- `data/`: copied Project 2 asset statistics, correlations, and locked signal data.
- `requirements.txt`: copied Project 2 dependency list.

The inherited frozen settings remain unchanged: one-month signal lag, 0.10% switching cost, 0.30% monthly bills return, 12-month holdout, and locked signal data.
