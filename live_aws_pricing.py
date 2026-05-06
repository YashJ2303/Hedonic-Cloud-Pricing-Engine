import requests
import streamlit as st
import re
import json
import boto3

VANTAGE_API_URL = "https://instances.vantage.sh/instances.json"

@st.cache_data(ttl=3600)
def fetch_vantage_data():
    try:
        response = requests.get(VANTAGE_API_URL, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch Vantage data: {e}")
        return None

def clean_api_network(val):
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

def get_live_instance_data(instance_type, region='us-east-1', aws_access_key=None, aws_secret_key=None):
    """
    Fetches live data. Uses official Boto3 Pricing API if keys are provided, else falls back to free Vantage API.
    """
    if aws_access_key and aws_secret_key:
        return get_boto3_pricing_data(instance_type, region, aws_access_key, aws_secret_key)
    else:
        return get_vantage_data(instance_type, region)

def get_vantage_data(instance_type, region):
    data = fetch_vantage_data()
    if not data: return None
    for instance in data:
        if instance.get('instance_type') == instance_type:
            pricing = instance.get('pricing', {})
            linux_pricing = pricing.get(region, {}).get('linux', {})
            ondemand_price = linux_pricing.get('ondemand')
            if ondemand_price is None: return None
            
            ram = instance.get('memory', 0)
            vcpu = instance.get('vCPU', 0)
            
            storage_spec = instance.get('storage')
            storage_gb = 0
            if storage_spec:
                nums = re.findall(r'\d+', str(storage_spec))
                if len(nums) >= 2: storage_gb = float(nums[0]) * float(nums[1])
                elif len(nums) == 1: storage_gb = float(nums[0])
            
            network_spec = instance.get('network_performance', '')
            match_gen = re.search(r'([a-z]+)(\d+)', str(instance_type).split('.')[0])
            generation = int(match_gen.group(2)) if match_gen else 4
            
            is_arm = 1 if (instance_type.startswith('a1') or '.g' in instance_type) else 0
            
            return {
                'price': float(ondemand_price),
                'RAM': ram, 'vCPU': vcpu, 'Storage': storage_gb,
                'Network': clean_api_network(network_spec),
                'is_burstable': 1 if instance.get('family', '').startswith('t') else 0,
                'is_gpu': 1 if instance.get('GPU') else 0,
                'is_dedicated': 0, 'Generation': generation,
                'is_arm': is_arm,
                'raw_network': network_spec, 'source': 'Vantage API'
            }
    return None

def get_boto3_pricing_data(instance_type, region_code, aws_access_key, aws_secret_key):
    """
    Queries the official AWS Pricing API using boto3.
    """
    region_map = {
        'us-east-1': 'US East (N. Virginia)',
        'us-east-2': 'US East (Ohio)',
        'us-west-1': 'US West (N. California)',
        'us-west-2': 'US West (Oregon)',
        'eu-west-1': 'EU (Ireland)',
    }
    location_name = region_map.get(region_code, 'US East (N. Virginia)')
    
    try:
        client = boto3.client(
            'pricing', 
            region_name='us-east-1', 
            aws_access_key_id=aws_access_key, 
            aws_secret_access_key=aws_secret_key
        )
        
        response = client.get_products(
            ServiceCode='AmazonEC2',
            Filters=[
                {'Type': 'TERM_MATCH', 'Field': 'instanceType', 'Value': instance_type},
                {'Type': 'TERM_MATCH', 'Field': 'location', 'Value': location_name},
                {'Type': 'TERM_MATCH', 'Field': 'operatingSystem', 'Value': 'Linux'},
                {'Type': 'TERM_MATCH', 'Field': 'preInstalledSw', 'Value': 'NA'},
                {'Type': 'TERM_MATCH', 'Field': 'tenancy', 'Value': 'Shared'},
                {'Type': 'TERM_MATCH', 'Field': 'capacitystatus', 'Value': 'Used'}
            ],
            MaxResults=1
        )
        
        if not response.get('PriceList'):
            st.warning(f"Boto3 found no pricing data for {instance_type} in {location_name}. Falling back to Vantage.")
            return get_vantage_data(instance_type, region_code)
            
        price_list_json = json.loads(response['PriceList'][0])
        attrs = price_list_json['product']['attributes']
        
        ram_str = attrs.get('memory', '0 GiB')
        ram = float(re.search(r'[\d\.]+', ram_str).group()) if re.search(r'[\d\.]+', ram_str) else 0
        vcpu = float(attrs.get('vcpu', 0))
        network_spec = attrs.get('networkPerformance', '')
        
        match_gen = re.search(r'([a-z]+)(\d+)', instance_type.split('.')[0])
        generation = int(match_gen.group(2)) if match_gen else 4
        is_arm = 1 if (instance_type.startswith('a1') or '.g' in instance_type) else 0
        
        terms = price_list_json.get('terms', {}).get('OnDemand', {})
        if not terms: return get_vantage_data(instance_type, region_code)
        
        term_id = list(terms.keys())[0]
        price_dims = terms[term_id].get('priceDimensions', {})
        dim_id = list(price_dims.keys())[0]
        price = float(price_dims[dim_id]['pricePerUnit']['USD'])
        
        return {
            'price': price, 'RAM': ram, 'vCPU': vcpu, 'Storage': 0,
            'Network': clean_api_network(network_spec),
            'is_burstable': 1 if instance_type.startswith('t') else 0,
            'is_gpu': 1 if 'gpu' in attrs.get('physicalProcessor', '').lower() else 0,
            'is_dedicated': 0, 'Generation': generation,
            'is_arm': is_arm,
            'raw_network': network_spec, 'source': 'AWS Official API'
        }
    except Exception as e:
        st.warning(f"Boto3 API Error: {e}. Ensure keys are correct. Falling back to Vantage.")
        return get_vantage_data(instance_type, region_code)
