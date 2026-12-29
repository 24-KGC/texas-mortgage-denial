# Predicting Mortgage Denial with Machine Learning: Evidence from Texas HMDA Data

Can public data predict whether a mortgage application will be denied? This project trains classification models on 886,272 Texas applications from 2022 and tests them on 2023, 2024 and 2025.

## Results

The final model is LightGBM with 37 features. Its cut-off (0.25) was chosen on 2022 data to catch 80% of denials, and nothing was changed for the later years.

| | 2023 | 2024 | 2025 |
|---|---|---|---|
| Applications | 667,398 | 694,141 | 732,644 |
| Recall (denials caught) | 81.9% | 78.9% | 76.4% |
| Precision (flags that were right) | 72.4% | 67.9% | 62.6% |
| ROC-AUC | 0.924 | 0.907 | 0.888 |

Early feasibility checks used 2023, so it was not completely unseen. 2024 and 2025 are the cleaner test.

Eight algorithms were compared on the same data. CatBoost scored 0.0006 higher than LightGBM in cross-validated PR-AUC, below the 0.005 needed to replace it (`notebooks/04e_eight_models.ipynb`).

## Data

* **Source:** [HMDA Data Browser](https://ffiec.cfpb.gov/data-browser/), published by the Consumer Financial Protection Bureau (CFPB) for the FFIEC.
* **Filter:** state Texas, action taken 1, 2 or 3 (approved or denied).
* **Reuse:** the CFPB [states](https://www.consumerfinance.gov/privacy/website-privacy-policy/) that information it creates is in the public domain. No separate named licence is attached to the dataset.
* **Column meanings:** [official HMDA field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields).

The raw files (262 to 517 MB each) are too large for GitHub. `download_data.py` fetches them from the official source and checks that they match the files used here. The cleaned 2022 and 2023 data is included in `data/processed/`.

## How to run

Python 3.12 or newer is needed.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python download_data.py          # 2022 and 2023; add --all for 2021 to 2025
jupyter lab
```

Then open a notebook and choose **Run > Run All Cells**. All notebooks are saved with their outputs, so they can also be read without running anything.

**Shortest route:** the cleaned data is included, so notebook 03 runs without any download. Notebook 05 also needs `models/random_forest.joblib` (519 MB, too large for GitHub), which notebook 04 creates.

| Notebook | What it does | Needs first | Time* |
|---|---|---|---|
| `01_data_and_eda` | Loads the raw data and finds columns that reveal the answer | Raw 2022, 2023 | under 1 min |
| `02_cleaning` | Cleans the data and creates features | Raw 2022, 2023 | under 1 min |
| `03_eda` | Explores 2022 and makes the charts | - | about 1 min |
| `04_modelling` | Compares and tunes the first three models | - | 24 min |
| `04b_recall_experiments` | Improves recall, then trains the final model | `02b`, `04` | 5 min |
| `04c_multi_year_experiments` | Tests the final model on later years | `02c` | 3 min |
| `04d_random_forest_tuning` | Tunes random forest as fully as LightGBM | - | 34 min |
| `04e_eight_models` | Compares eight algorithms | - | 71 min |
| `05_evaluation` | Final results, SHAP explanations and fairness | `04` | 5 min |

Side experiments also use `02b_cleaning_with_2021` (raw 2021 to 2023) and `02c_cleaning_2022_2025` (raw 2022 to 2025). These are notebook 02 with other years.

\* Modelling notebooks were timed on a 20-core computer. `04e` also used an NVIDIA RTX 3090; it runs without a graphics card, but more slowly.

## Folders

| Folder | Contents |
|---|---|
| `notebooks/` | All code, with explanations and saved outputs |
| `data/processed/` | Cleaned training (2022) and test (2023) data |
| `models/` | Trained models, their settings and the cut-off |
| `results/` | Result tables behind the report |
| `figures/` | Charts used in the report |

Random seeds are fixed, but small differences in the last decimals are possible on other hardware.
