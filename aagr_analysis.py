import numpy as np
import pandas as pd

def compute_aagr(model_panel):
    """
    Computes At and AAGR from the time dummy coefficients (Model 3 or 4).
    Replicates Equations 12 and 13 from Wu et al. (2021).
    """
    params = model_panel.params
    years = np.arange(2008, 2018)
    
    # Delta coefficients (relative to 2008)
    deltas = {2008: 0.0}
    for y in years[1:]:
        deltas[y] = params.get(f'd{y}', 0.0)
        
    # At = exp(delta_t - delta_{t-1}) - 1
    # Eq 12 from paper
    at_values = []
    for i in range(1, len(years)):
        y_curr = years[i]
        y_prev = years[i-1]
        at = np.exp(deltas[y_curr] - deltas[y_prev]) - 1
        at_values.append(at)
        
    # AAGR = mean(At)
    # Eq 13 from paper
    aagr = np.mean(at_values)
    
    return at_values, aagr

def moores_law_comparison(at_values):
    """
    Compares computed AAGR against Moore's Law (-50%).
    """
    moores_rate = -0.50
    comparison = {
        'Cloud AAGR': np.mean(at_values),
        'Moore Law': moores_rate,
        'Gap': np.mean(at_values) - moores_rate
    }
    return comparison

if __name__ == "__main__":
    from data_generator import generate_cloud_data
    from hedonic_models import run_hedonic_models
    
    df = generate_cloud_data()
    models = run_hedonic_models(df)
    at_vals, aagr = compute_aagr(models['Model 3'])
    
    print(f"AAGR: {aagr:.4%}")
    print(f"Annual Rates: {[f'{x:.2%}' for x in at_vals]}")
    print(f"Comparison: {moores_law_comparison(at_vals)}")
