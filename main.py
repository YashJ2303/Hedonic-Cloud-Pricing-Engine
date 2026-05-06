import pandas as pd
import numpy as np
from data_generator import generate_cloud_data
from hedonic_models import run_hedonic_models_v2, print_model_summary
from aagr_analysis import compute_aagr, moores_law_comparison
from price_predictor import predict_price, calculate_accuracy
from visualizations import generate_all_plots

def main():
    print("Starting Cloud Hedonic Pricing Analysis (Wu et al. 2021 Replication)")
    
    # 1. Dataset Simulation
    print("\n[1/6] Simulating Cloud Dataset...")
    df = generate_cloud_data()
    print(f"   - Generated {len(df)} records across 5 CSPs (2008-2017)")
    
    # 2. Regression Models
    print("\n[2/6] Running Hedonic Regression Models...")
    models = run_hedonic_models_v2(df)
    for name, model in models.items():
        print(f"   - {name} R-squared: {model.rsquared:.4f}")
    
    # Print full summary for Model 4
    print_model_summary("Model 4 (Full Hedonic)", models['Model 4'])
    
    # 3. AAGR Analysis
    print("\n[3/6] Computing AAGR and Moore's Law Comparison...")
    at_vals, aagr = compute_aagr(models['Model 4'])
    comparison = moores_law_comparison(at_vals)
    print(f"   - Average Annual Growth Rate (AAGR): {aagr:.2%}")
    print(f"   - Moore's Law Benchmark: {comparison['Moore Law']:.2%}")
    print(f"   - AAGR Gap: {comparison['Gap']:.2%}")
    
    # 4. Price Prediction
    print("\n[4/6] Testing Price Prediction (Sample m4.10xlarge equivalent)...")
    # Sample instance features
    sample_features = {
        'const': 1, 'RAM': 160, 'RAM2': 160**2, 'RAM3': 160**3, 
        'vCPU': 40, 'vCPU2': 40**2, 'vCPU3': 40**3,
        'Storage': 0, 'Network': 6,
        'is_burstable': 0, 'is_dedicated': 0, 'is_gpu': 0, 
        'global_footprint': 1, 'free_transfer': 1, 'collocation': 0
    }
    # Add 2017 dummy
    for y in range(2009, 2018):
        sample_features[f'd{y}'] = 1 if y == 2017 else 0
        
    sample_df = pd.DataFrame([sample_features])[models['Model 4'].model.exog_names]
    pred = predict_price(models['Model 4'], sample_df)
    print(f"   - Predicted Price: ${pred['Predicted Price']:.4f}/hr")
    print(f"   - 95% CI: [${pred['CI Lower']:.4f}, ${pred['CI Upper']:.4f}]")
    print(f"   - Model Accuracy: {calculate_accuracy(models['Model 4'], df):.2f}%")
    
    # 5. Extrinsic Value Analysis (AEPV)
    print("\n[5/6] Analyzing Extrinsic Values...")
    ext_vars = ['is_burstable', 'is_dedicated', 'is_gpu', 'global_footprint', 'free_transfer', 'collocation']
    coeffs = models['Model 4'].params
    premiums = [np.exp(coeffs[v]) - 1 for v in ext_vars if v in coeffs]
    aepv = np.mean(premiums) * 100
    print(f"   - Average Extrinsic Price Value (AEPV): {aepv:.2f}% (Target: ~43.4%)")
    
    # 6. Visualizations
    print("\n[6/6] Generating Visualizations...")
    generate_all_plots(df, models, at_vals)
    
    print("\nAnalysis Complete! See generated plots and summary above.")
    print("\nTo run the interactive dashboard, use: streamlit run dashboard.py")

if __name__ == "__main__":
    main()
