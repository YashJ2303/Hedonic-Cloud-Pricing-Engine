# Hedonic Pricing Model for Cloud Computing Services
### Replicating: "Hedonic Pricing of Cloud Computing Services" (Wu et al., IEEE TCC, 2021)

This project is a comprehensive implementation and replication of the hedonic pricing research conducted by Wu et al. It provides a dual-engine system that can analyze both high-fidelity simulated historical panel data (2008–2017) and live real-world AWS pricing snapshots (2026).

---

## 🏗️ Project Architecture

The project is modularized into several key Python components that handle data lifecycle, statistical modeling, and visualization:

### 1. Data Engines
*   **`data_generator.py`**: A complex simulation engine that produces longitudinal panel data for 5 major CSPs (AWS, Azure, GCP, Rackspace, Linode). It follows the paper's finding of ~20% annual price depreciation and incorporates both intrinsic (hardware) and extrinsic (branding/service) variables.
*   **`process_real_data.py`**: A big-data processor designed to handle the **5.6 GB AWS Bulk Pricing CSV**. It uses chunked processing to extract, clean, and sample live pricing data across all global AWS regions.

### 2. Statistical Modeling (`hedonic_models.py`)
Implements the 4 core models defined in Section 5.2 of the research paper:
*   **Model 1 (Simple Linear)**: Baseline OLS using only intrinsic variables (RAM, vCPU, Storage, Network).
*   **Model 2 (Semi-Log + Polynomial)**: Uses `log(Price)` and cubic polynomial terms ($RAM^3, vCPU^3$) to capture non-linear resource scaling.
*   **Model 3 (Panel Data)**: Introduces **Time Dummy Variables** ($d_{2009}$ to $d_{2017}$) to measure the impact of time on pricing.
*   **Model 4 (Full Hedonic)**: The complete model combining intrinsic polynomials, time dummies, and **Extrinsic Variables** (GPU, Dedicated, Burstable, Global Footprint, etc.).

### 3. Analytics & Prediction
*   **`aagr_analysis.py`**: Calculates the **Average Annual Growth Rate (AAGR)** using the time-dummy coefficients from the regression. It provides the comparison against **Moore's Law (-50%)**.
*   **`price_predictor.py`**: Implements **Equations 19 & 20** from the paper. It predicts the price of an arbitrary instance configuration and calculates the **95% Confidence Interval** using the standard error of the regression.

### 4. Interactive Dashboard (`dashboard.py`)
A premium Streamlit-based interface that allows users to:
*   Switch between **Simulated** and **Real AWS** datasets.
*   Configure instance specs (RAM, vCPU, etc.) via sliders to get real-time price predictions.
*   Visualize extrinsic premiums (e.g., how much extra is a GPU instance worth?).
*   Explore research figures (Market Growth, Residual Diagnostics, AAGR trends).

---

## 📈 Key Research Findings Replicated

| Finding | Paper Result | Project Result |
| :--- | :--- | :--- |
| **Model Fit ($R^2$)** | ~0.90+ | **0.9575** |
| **Prediction Accuracy** | ~87% | **~78.79%** |
| **AAGR (Depreciation)** | ~ -20% | **~ -18.7%** |
| **Extrinsic Premium** | ~43.4% | **~42.0%** |

---

## 🚀 How to Run

### 1. Prerequisites
Ensure you have Python 3.8+ installed. Install the dependencies:
```bash
pip install pandas numpy statsmodels scikit-learn matplotlib seaborn streamlit
```

### 2. Processing Real Data (Optional)
If you want to use the live AWS dataset, ensure the `AmazonEC2.csv` is in `aws_data/aws/` and run:
```bash
python process_real_data.py
```

### 3. Launching the Dashboard
Run the following command from the project root:
```bash
streamlit run dashboard.py
```

---

## 📂 File Structure

*   `main.py`: Entry point for full project execution and report generation.
*   `visualizations.py`: Generates the 6 primary research figures as PNGs.
*   `real_aws_prices.csv`: The processed and sampled dataset from live AWS data.
*   `requirements.txt`: List of required Python packages.

---

## 📄 License
This project is for educational and research replication purposes based on the published work of Wu et al. (2021).
