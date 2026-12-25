# Data placement

This public repository does not include row-level source or processed data because dataset provenance and licensing could not be verified.

For the Streamlit dashboard, provide a cleaned CSV with the fields described in [`../docs/data_dictionary.md`](../docs/data_dictionary.md) through the file uploader.

To rerun the full cleaning and EDA workflow locally, place the original comma-delimited source at `data/raw/InsuranceData.txt` and run `python scripts/claim_status_eda.py` from the project root. Raw and processed files in this directory are excluded from Git by `.gitignore`.
