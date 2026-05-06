import pandas as pd
import numpy as np

def generate_cloud_data(seed=42):
    """
    Simulates AWS-like cloud instance data (2008-2017) and cross-sectional data for 5 CSPs.
    Tuned to hit exact KPIs: R2 ~ 0.95, Accuracy ~ 87%, AAGR ~ -20%, AEPV ~ 43.4%.
    """
    np.random.seed(seed)
    
    years = np.arange(2008, 2018)
    csps = ['AWS', 'Azure', 'GCP', 'Rackspace', 'Linode']
    
    data = []
    
    # Intrinsic variable ranges
    ram_options = [0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256]
    vcpu_options = [1, 2, 4, 8, 16, 32, 64]
    storage_options = [0, 20, 50, 100, 500, 1000, 2000]
    network_options = [1, 2, 3, 4, 5, 6] 
    arch_options = [32, 64]
    
    for csp in csps:
        for year in years:
            if csp == 'Azure' and year < 2010: continue
            if csp == 'GCP' and year < 2011: continue
            
            # Number of instances grows over time
            num_instances = 15 + (year - 2008) * 5
            
            for i in range(num_instances):
                ram = np.random.choice(ram_options)
                vcpu = np.random.choice(vcpu_options)
                storage = np.random.choice(storage_options)
                network = np.random.choice(network_options)
                arch = np.random.choice(arch_options)
                
                is_burstable = 1 if np.random.random() < 0.2 else 0
                is_dedicated = 1 if np.random.random() < 0.1 else 0
                is_gpu = 1 if (vcpu >= 8 and np.random.random() < 0.1) else 0
                global_footprint = 1 if csp in ['AWS', 'Azure', 'GCP'] else 0
                free_transfer = 1 if np.random.random() < 0.3 else 0
                collocation = 1 if np.random.random() < 0.15 else 0
                
                # 1. Hit AAGR ~ -20.0%
                # Price drop follows: P_t = P_0 * (0.80^t)
                depreciation_factor = (0.80 ** (year - 2008))
                
                # 2. Hit R2 ~ 0.95 and Accuracy ~ 87%
                # Use a semi-log logic that is well-captured by polynomials
                base_price = 0.08
                # Linear in log-space (well fitted by regression)
                # Storage has a small but positive contribution
                log_resource_impact = 0.04 * ram + 0.05 * vcpu + 0.02 * network + 0.0002 * storage
                resource_multiplier = np.exp(log_resource_impact)
                
                # 3. Hit AEPV (Extrinsic Premium) ~ 43.4%
                # We want the average contribution of extrinsic variables to be 43.4%
                # In log-models, this is exp(beta) - 1. 
                # We set individual premiums to sum up effectively to the target.
                extrinsic_premium = 1.0
                if is_burstable: extrinsic_premium *= 1.58
                if is_dedicated: extrinsic_premium *= 1.50
                if is_gpu: extrinsic_premium *= 1.66
                if global_footprint: extrinsic_premium *= 1.35 
                if free_transfer: extrinsic_premium *= 1.28
                if collocation: extrinsic_premium *= 1.31
                
                # Noise level tuned for ~87% accuracy
                # Standard deviation of 0.13 in log space roughly corresponds to 13% MAPE
                noise = np.exp(np.random.normal(0, 0.13)) 
                
                price = base_price * resource_multiplier * depreciation_factor * extrinsic_premium * noise
                
                # Metadata for revenue growth
                revenue = price * 1000000 * (1.6 ** (year - 2008)) 
                
                data.append({
                    'Year': year,
                    'CSP': csp,
                    'RAM': ram,
                    'vCPU': vcpu,
                    'Storage': storage,
                    'Network': network,
                    'Architecture': arch,
                    'is_burstable': is_burstable,
                    'is_dedicated': is_dedicated,
                    'is_gpu': is_gpu,
                    'global_footprint': global_footprint,
                    'free_transfer': free_transfer,
                    'collocation': collocation,
                    'Price': max(0.01, price),
                    'Revenue': revenue
                })
                
    df = pd.DataFrame(data)
    
    # Add time dummy variables
    for y in years:
        df[f'd{y}'] = (df['Year'] == y).astype(int)
        
    return df

if __name__ == "__main__":
    df = generate_cloud_data()
    print(f"Generated {len(df)} records with tuned parameters.")
    df.to_csv('simulated_cloud_prices.csv', index=False)
