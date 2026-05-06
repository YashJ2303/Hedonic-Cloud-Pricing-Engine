import numpy as np
import pandas as pd

def calculate_implicit_prices(model, predicted_price):
    """
    Implements Equation 16: P_implicit = P * beta
    Calculates the marginal cost of hardware attributes.
    """
    coeffs = model.params
    # Variables for which we want implicit prices
    targets = ['RAM', 'vCPU', 'Storage', 'Network', 'RAM_vCPU', 'Generation']
    
    implicit_prices = {}
    for var in targets:
        if var in coeffs:
            # For semi-log models, the implicit price is Price * coefficient
            implicit_prices[var] = predicted_price * coeffs[var]
            
    return implicit_prices

def calculate_pure_price_index(model, base_year=2008):
    """
    Implements the logic for Figure 7: Pure Price Index.
    Extracts time dummy coefficients and converts to an index (Base=100).
    """
    coeffs = model.params
    index_data = {base_year: 100.0}
    
    # Paper uses d2009...d2017
    for yr in range(2009, 2018):
        dummy_col = f'd{yr}'
        if dummy_col in coeffs:
            # Index = 100 * exp(beta_t)
            index_val = 100.0 * np.exp(coeffs[dummy_col])
            index_data[yr] = index_val
        else:
            # If not in model, price stays at base level or missing
            index_data[yr] = index_data.get(yr-1, 100.0)
            
    return pd.Series(index_data).sort_index()

def calculate_provider_preiums(df, model_func):
    """
    Implements Cross-CSP analysis logic for Table 8.
    """
    # We need to ensure CSP dummy variables are present
    df_with_csps = df.copy()
    csps = df['CSP'].unique()
    
    # We use 'Linode' or the first CSP as the baseline (omitted)
    baseline = 'Linode' if 'Linode' in csps else csps[0]
    csp_vars = []
    
    for csp in csps:
        if csp != baseline:
            col = f'csp_{csp}'
            df_with_csps[col] = (df_with_csps['CSP'] == csp).astype(int)
            csp_vars.append(col)
            
    # Run a special regression including these CSP dummies
    # Using the Model 4 structure from the paper
    models = model_func(df_with_csps)
    m4 = models['Model 4']
    
    coeffs = m4.params
    premiums = {baseline: 0.0} # Baseline is 0% premium
    for csp_col in csp_vars:
        csp_name = csp_col.replace('csp_', '')
        if csp_col in coeffs:
            # Premium % = (exp(beta) - 1) * 100
            premiums[csp_name] = (np.exp(coeffs[csp_col]) - 1) * 100
            
    return premiums
