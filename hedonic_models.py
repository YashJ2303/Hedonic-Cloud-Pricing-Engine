import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.metrics import r2_score

def run_hedonic_models_v2(df):
    """
    Implements 4 Hedonic Regression Models as described in Wu et al. (2021).
    """
    results = {}
    # Work on the dataframe in-place to ensure features are available for the dashboard
    is_real_data = 'Location' in df.columns or 'Family' in df.columns
    
    # Preprocessing: Model 2-4 often use log(Price) as dependent variable
    df['log_Price'] = np.log(df['Price'])
    
    # Ensure all possible columns exist (fill with 0 if missing) to avoid KeyErrors
    intrinsic_vars = ['RAM', 'vCPU', 'Storage', 'Network']
    extrinsic_vars = ['is_burstable', 'is_dedicated', 'is_gpu', 'is_arm', 'global_footprint', 'free_transfer', 'collocation']
    
    # Advanced Features for Real Data
    if 'Generation' in df.columns:
        extrinsic_vars.append('Generation')
        
    # Ensure baseline columns exist before calculating interactions
    for col in intrinsic_vars + extrinsic_vars:
        if col not in df.columns:
            df[col] = 0
            
    # Interaction and Log terms
    df['RAM_vCPU'] = df['RAM'] * df['vCPU']
    df['log_RAM'] = np.log(df['RAM'].replace(0, 0.1))
    df['log_vCPU'] = np.log(df['vCPU'].replace(0, 0.1))
    
    # Log-Polynomial terms (as per Table 6 in Wu et al.)
    df['log_RAM2'] = df['log_RAM']**2
    df['log_RAM3'] = df['log_RAM']**3
    df['log_vCPU2'] = df['log_vCPU']**2
    df['log_vCPU3'] = df['log_vCPU']**3
    
    advanced_intrinsic_vars = ['RAM_vCPU', 'log_RAM', 'log_vCPU', 'log_RAM2', 'log_RAM3', 'log_vCPU2', 'log_vCPU3']
    
    # ARM-specific interaction terms (Real data often prices ARM differently per unit)
    df['arm_log_RAM'] = df['is_arm'] * df['log_RAM']
    df['arm_log_vCPU'] = df['is_arm'] * df['log_vCPU']
    extrinsic_vars.extend(['arm_log_RAM', 'arm_log_vCPU'])
    
    if 'Generation' in df.columns:
        df['arm_gen'] = df['is_arm'] * df['Generation']
        extrinsic_vars.append('arm_gen')
    
    # Region dummies (for Real AWS data)
    if 'Location' in df.columns:
        # Get top 10 locations to keep feature space manageable
        top_locs = df['Location'].value_counts().nlargest(10).index
        for loc in top_locs:
            # Clean column name
            clean_name = f"loc_{loc.replace(' ', '_').replace('(', '').replace(')', '').replace('.', '').replace('-', '_')}"
            df[clean_name] = (df['Location'] == loc).astype(int)
            extrinsic_vars.append(clean_name)
            
    # Family dummies (for Real AWS data)
    if 'Family' in df.columns:
        top_families = df['Family'].value_counts().nlargest(20).index
        for fam in top_families:
            clean_name = f"fam_{fam}"
            df[clean_name] = (df['Family'] == fam).astype(int)
            extrinsic_vars.append(clean_name)
            
    time_dummies = [f'd{y}' for y in range(2009, 2018)]
    
    all_possible_cols = intrinsic_vars + advanced_intrinsic_vars + extrinsic_vars + time_dummies + ['d2008']
    for col in all_possible_cols:
        if col not in df.columns:
            df[col] = 0
            
    # Model 1: Simple OLS linear regression (intrinsic variables only)
    X1 = df[intrinsic_vars]
    X1 = sm.add_constant(X1)
    y1 = df['Price']
    model1 = sm.OLS(y1, X1).fit()
    results['Model 1'] = model1
    
    # Model 2: Semi-log OLS with polynomial + log terms
    df['RAM2'] = df['RAM']**2
    df['RAM3'] = df['RAM']**3
    df['vCPU2'] = df['vCPU']**2
    df['vCPU3'] = df['vCPU']**3
    
    poly_cols = ['RAM', 'RAM2', 'RAM3', 'vCPU', 'vCPU2', 'vCPU3', 'Storage', 'Network', 'RAM_vCPU', 'log_RAM', 'log_vCPU']
    
    # We use a purely log-linear setup for real data to prevent polynomial explosion on extreme inputs
    log_cols = ['log_RAM', 'log_vCPU', 'log_RAM2', 'log_RAM3', 'log_vCPU2', 'log_vCPU3', 'RAM_vCPU', 'Storage', 'Network']
    
    # Model 2 and 4 should use the advanced terms
    model2_cols = poly_cols
    model4_cols = log_cols if is_real_data else poly_cols
    
    X2 = df[model2_cols]
    X2 = sm.add_constant(X2)
    y2 = df['log_Price']
    model2 = sm.OLS(y2, X2).fit()
    results['Model 2'] = model2
    
    # Model 3: Panel data regression with time dummy variables (d2008-d2017)
    X3 = df[intrinsic_vars + time_dummies]
    X3 = sm.add_constant(X3)
    y3 = df['log_Price']
    model3 = sm.OLS(y3, X3).fit()
    results['Model 3'] = model3
    
    # Model 4: Full cross-sectional hedonic model
    # Use log-log for Real AWS data to avoid extrapolation explosions. Use Poly for simulated data (which was generated using poly).
    if is_real_data:
        X4 = df[model4_cols + extrinsic_vars + time_dummies]
    else:
        X4 = df[model4_cols + extrinsic_vars + time_dummies]
        
    X4 = sm.add_constant(X4)
    y4 = df['log_Price']
    model4 = sm.OLS(y4, X4).fit()
    results['Model 4'] = model4
    
    return results

def print_model_summary(name, model):
    print(f"\n{'='*20} {name} Summary {'='*20}")
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"Adj. R-squared: {model.rsquared_adj:.4f}")
    print(f"F-statistic: {model.fvalue:.4f}")
    print("\nCoefficients and P-values:")
    summary_df = pd.concat([model.params, model.pvalues], axis=1)
    summary_df.columns = ['Coefficient', 'P-value']
    print(summary_df)

if __name__ == "__main__":
    from data_generator import generate_cloud_data
    df = generate_cloud_data()
    models = run_hedonic_models(df)
    for name, model in models.items():
        print_model_summary(name, model)
