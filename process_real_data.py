import pandas as pd
import numpy as np
import os
import re

def process_aws_dataset(input_file, output_file, sample_size=5000):
    """
    Samples and cleans the real AWS pricing dataset.
    """
    print(f"Reading {input_file}...")
    
    chunks = pd.read_csv(input_file, chunksize=100000, low_memory=False)
    
    sampled_chunks = []
    total_rows = 0
    
    for chunk in chunks:
        chunk['PricePerUnit'] = pd.to_numeric(chunk['PricePerUnit'], errors='coerce')
        
        mask = (
            (chunk['TermType'] == 'OnDemand') & 
            (chunk['Unit'] == 'Hrs') & 
            (chunk['PricePerUnit'] > 0) & 
            (chunk['Operating System'] == 'Linux') & 
            (chunk['Pre Installed S/W'].isna())
        )
        filtered = chunk[mask].copy()
        
        if not filtered.empty:
            sampled_chunks.append(filtered)
            total_rows += len(filtered)
        
        if total_rows >= sample_size * 5:
            break
            
    if not sampled_chunks:
        print("No valid data found in sample.")
        return
        
    full_sample = pd.concat(sampled_chunks)
    
    # Stratified/Balanced Sampling: Ensure we have enough ARM instances
    arm_instances = full_sample[full_sample['Instance Type'].apply(check_arm)]
    x86_instances = full_sample[~full_sample['Instance Type'].apply(check_arm)]
    
    print(f"Found {len(arm_instances)} ARM instances and {len(x86_instances)} x86 instances.")
    
    # We want at least 20% of our sample to be ARM if possible
    target_arm = min(len(arm_instances), int(sample_size * 0.3))
    target_x86 = sample_size - target_arm
    
    df_arm = arm_instances.sample(target_arm)
    df_x86 = x86_instances.sample(min(len(x86_instances), target_x86))
    
    df = pd.concat([df_arm, df_x86]).sample(frac=1).copy() # Shuffle
    
    
    # Cleaning columns
    def clean_ram(val):
        try:
            return float(str(val).split(' ')[0].replace(',', ''))
        except:
            return 0.0

    def clean_vcpu(val):
        try:
            return float(val)
        except:
            return 0.0

    def clean_storage(val):
        # Extract GB from strings like "2 x 150 NVMe SSD" or "EBS only"
        try:
            val_str = str(val).lower()
            if 'ebs' in val_str: return 0.0
            nums = re.findall(r'\d+', val_str.replace(',', ''))
            if len(nums) >= 2:
                return float(nums[0]) * float(nums[1])
            elif len(nums) == 1:
                return float(nums[0])
            return 0.0
        except:
            return 0.0

    def clean_network(val):
        # Map network speeds to 1-6 scale similar to synthetic data
        try:
            val_str = str(val).lower()
            if 'low' in val_str: return 1.0
            if 'moderate' in val_str: return 2.0
            if 'high' in val_str: return 3.0
            num = re.search(r'\d+', val_str)
            if not num: return 1.0
            speed = float(num.group())
            if 'gigabit' in val_str or 'gbps' in val_str:
                speed *= 1000
                
            if speed <= 1000: return 1.0
            elif speed <= 2500: return 2.0
            elif speed <= 5000: return 3.0
            elif speed <= 10000: return 4.0
            elif speed <= 25000: return 5.0
            else: return 6.0
        except:
            return 1.0

    df['RAM'] = df['Memory'].apply(clean_ram)
    df['vCPU'] = df['vCPU'].apply(clean_vcpu)
    df['Storage'] = df['Storage'].apply(clean_storage)
    df['Network'] = df['Network Performance'].apply(clean_network)
    df['Price'] = df['PricePerUnit']
    
    # Create extrinsic proxies
    def get_generation(instance_type):
        match = re.search(r'([a-z]+)(\d+)', str(instance_type).split('.')[0])
        return int(match.group(2)) if match else 4
        
    df['Generation'] = df['Instance Type'].apply(get_generation)
    df['is_dedicated'] = (df['Tenancy'] == 'Dedicated').astype(int)
    df['is_gpu'] = df['GPU'].notna().astype(int)
    df['is_burstable'] = df['Instance Type'].fillna('').str.startswith('t').astype(int)
    
    def check_arm(it):
        it = str(it).lower()
        return 1 if (it.startswith('a1') or '.g' in it or 'graviton' in it) else 0
    df['is_arm'] = df['Instance Type'].apply(check_arm)
    
    def get_family(it):
        return str(it).split('.')[0]
    df['Family'] = df['Instance Type'].apply(get_family)
    
    # Select final columns
    final_cols = ['Instance Type', 'Location', 'RAM', 'vCPU', 'Storage', 'Network', 'Price', 'is_dedicated', 'is_gpu', 'is_burstable', 'Generation', 'is_arm', 'Family']
    df = df[final_cols]
    
    df = df.dropna(subset=['Price', 'RAM', 'vCPU'])
    
    # Filter extreme outliers to match synthetic domain (prevents polynomial explosion)
    df = df[(df['RAM'] <= 512) & (df['vCPU'] <= 128)]
    
    df.to_csv(output_file, index=False)
    print(f"Saved {len(df)} cleaned records to {output_file}")

if __name__ == "__main__":
    input_path = 'aws_data/aws/AmazonEC2.csv'
    if os.path.exists(input_path):
        process_aws_dataset(input_path, 'real_aws_prices.csv', sample_size=10000)
    else:
        print(f"File {input_path} not found.")
