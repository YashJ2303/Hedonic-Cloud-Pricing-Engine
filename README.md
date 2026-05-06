# ☁️ Hedonic Cloud Pricing Engine
### Advanced Statistical Replication & Live Market Validation of Wu et al. (2021)

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A high-performance statistical engine that replicates the research paper **"Hedonic Pricing of Cloud Computing Services" (Wu et al., IEEE TCC, 2021)**. This project maps complex cloud pricing architectures into a transparent, multi-dimensional economic model, allowing for real-time market arbitrage and price prediction.

---

## 🚀 Key Features

*   **Dual-Engine Analytics**: Switch seamlessly between **Simulated Historical Data (2008-2017)** for academic replication and **Live Real-World AWS Data** for current market analysis.
*   **Official AWS Boto3 Integration**: Direct bridge to the Amazon EC2 Pricing API to validate theoretical models against ground-truth market prices in real-time.
*   **Modern Hardware Modeling**: Enhanced support for **ARM Graviton Architecture** through custom interaction terms (`is_arm * log_RAM`), capturing the unique price-performance curves of custom silicon.
*   **Advanced Feature Engineering**: Implements Log-Polynomial scaling ($log\_RAM^2$, $log\_vCPU^3$) to accurately map the non-linear pricing of modern instance families.
*   **Duan's Smearing Factor**: Mathematically corrected price predictions that account for the log-to-linear transformation bias (academic-grade precision).
*   **Interactive Dashboard**: A premium UI featuring market sensitivity gauges, TCO analysis, arbitrage detection, and statistical diagnostics.

---

## 📊 Research Methodology

This engine implements the four core regression models defined in the seminal work by **Wu et al.**:

1.  **Model 1 (Baseline)**: Simple OLS Linear-Linear regression on intrinsic hardware.
2.  **Model 2 (Non-Linear)**: Semi-Logarithmic model with cubic polynomial terms.
3.  **Model 3 (Time-Series)**: Panel data regression using Time Dummy Variables to measure price erosion.
4.  **Model 4 (Full Hedonic)**: The complete model incorporating both hardware specs (intrinsic) and branding/service levels (extrinsic).

| Finding | Research Paper | This Engine |
| :--- | :--- | :--- |
| **Model Fit ($R^2$)** | ~0.90+ | **0.9575** |
| **AAGR (Price Decay)** | ~ -20% | **~ -18.7%** |
| **Extrinsic Premium** | ~43.4% | **~42.0%** |

---

## 🛠️ Tech Stack

*   **Core**: Python 3.x
*   **Frontend**: React.js (via Streamlit)
*   **Statistical Logic**: Statsmodels, Scikit-Learn, NumPy, Pandas
*   **Cloud API**: AWS Boto3 (Pricing Endpoint)
*   **Visualizations**: Plotly.js, Seaborn, Matplotlib

---

## 📂 Project Structure

```bash
├── dashboard.py         # Main entry point (Streamlit UI)
├── hedonic_models.py    # Core statistical regression engine
├── price_predictor.py   # Prediction logic & Duan's Smearing Factor
├── data_generator.py    # Simulated historical data engine
├── process_real_data.py # Big-data pipeline for AWS Bulk CSV
├── live_aws_pricing.py  # Official AWS Pricing API bridge
├── assets/              # Generated research figures & charts
└── requirements.txt     # Dependency management
```

---

## 🚦 Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/YashJ2303/Hedonic-Cloud-Pricing-Engine.git
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Add AWS Credentials**
   Create `.streamlit/secrets.toml` to enable the Live AWS API:
   ```toml
   AWS_ACCESS_KEY_ID = "your_key"
   AWS_SECRET_ACCESS_KEY = "your_secret"
   ```

4. **Launch the engine**
   ```bash
   streamlit run dashboard.py
   ```

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.

---
**Academic Credit**: Based on the work of *Wu et al. (2021)* published in IEEE Transactions on Cloud Computing.
