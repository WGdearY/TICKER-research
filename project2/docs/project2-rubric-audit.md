# Project 2 Rubric Audit

This map matches the finished written and runnable deliverable to the course's 300-point analytic rubric.

| Rubric criterion | Evidence in this project | Status |
|---|---|---|
| Problem definition and decision usefulness | `README.md`, app Mandate tab, and `decision-memo.md` name the committee, decision, horizon, constraints, scope boundary, and the unresolved committee question. | Met |
| Data integrity and traceability | `data/` contains the inputs; the app's Data Card and `validation-and-ai-use.md` record source, definition, as-of date, timing, revisions, missingness, and the point-in-time rule. | Met |
| Financial soundness and judgment | The app compares equal-weight, inverse-volatility, and a 40/60 mechanics probe; applies transaction costs; displays stress tests; and gives a defer/reject decision with monitoring and reversal conditions. | Met |
| Technical execution and usability | `README.md` gives setup instructions; `requirements.txt` has the only dependency; the app uses no credentials; `test_engine.py` supplies reproducible checks. | Met |
| Validation, sensitivity, and reproducibility | Known-answer checks, frozen holdout, placebo, transaction costs, changed-input record, limitations, and regression tests are in `validation-and-ai-use.md` and `test_engine.py`. | Met |
| Professional communication | Decision memo, README, rubric audit, submission manifest, and three recording-ready scripts are in `docs/`. | Written surfaces met; videos must still be recorded and the resulting transcripts verified before submission. |

## Final Pre-Submission Check

1. Run `python3 -m unittest -v test_engine.py` from `project2/` and confirm `OK`.
2. Run `streamlit run app.py`; confirm all four tabs load.
3. Record the three YouTube videos using the scripts in this directory. Keep each topic distinct: system/thinking change plus AI-output check, codebase walkthrough, and committee presentation.
4. Replace each script-derived transcript with the exact words spoken in its matching video, then change the corresponding manifest status to `included`.
5. Add the final AI-use disclosure required by the instructor and submit the manifest, `decision-memo.md`, `validation-and-ai-use.md`, and corrected transcripts through Brightspace.
