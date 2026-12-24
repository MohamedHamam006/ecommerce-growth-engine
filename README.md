# E-Commerce Product Growth, A/B Testing & Retention Engine

End-to-end portfolio project built with Python, statistical inference, Cohort Analysis, RFM segmentation, and an interactive **Streamlit** Web App.

![Demo](docs/demo.gif)

## Key Business Findings
- **A/B Testing (`ab_data.csv` — 290,584 clean users):** `control` (`12.0386%`) vs `treatment` (`11.8808%`, delta `-0.1578%`, 95% CI `[-0.3938%, +0.0781%]`, Z-test `p = 0.1899`, Chi-Square `p = 0.1918`). **Decision: NO-GO for roll-out** of the new landing page without further iterations.
- **Cohort Retention (*Online Retail II UCI* — 805,549 clean rows):** average Month-1 retention rate of **21.17%**, highlighting strong seasonality and the need for post-first-order reactivation flows.
- **RFM Segmentation (5,878 customers):** **Champions** (1,482 customers, avg spend `8,294.97`, recency `20.37` days) and **Loyal Customers** (1,221 customers) drive core value; **At Risk** (824 customers) require targeted win-back campaigns, while **Hibernating / Lost** (1,908 customers) should be managed with low-cost outreach.

## Repository Structure
- `notebooks/01_ab_testing.ipynb` — Experiment cleaning, Z-test, Chi-Square test, and 95% Confidence Interval.
- `notebooks/02_cohort_retention.ipynb` — Transaction cleaning, cohort matrix, and Plotly heatmap.
- `notebooks/03_rfm_segmentation.ipynb` — R/F/M calculation, quintile scoring, and CRM segmentation.
- `app/streamlit_app.py` — 3-tab interactive dashboard.

## How to Run Locally
1. Create and activate a virtual environment (`.venv`) and install dependencies (`pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`, `plotly`, `seaborn`, `matplotlib`, `jupyter`, `openpyxl`, `streamlit`).
2. Place raw datasets inside `data/raw/` and run the 3 notebooks in order to generate the processed CSVs in `data/processed/`.
3. Launch the web app:
   ```bash
   streamlit run app/streamlit_app.py
   ```

---
Built by **Mohamed Hamam**
