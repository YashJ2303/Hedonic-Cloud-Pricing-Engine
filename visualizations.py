import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from hedonic_models import run_hedonic_models_v2

def plot_fig1_growth(df):
    """Fig 1: Revenue and Characteristics Growth."""
    aws_df = df[df['CSP'] == 'AWS'].groupby('Year').agg({
        'Revenue': 'sum',
        'is_burstable': 'count' # Proxy for number of instance types
    }).reset_index()
    aws_df.columns = ['Year', 'Revenue', 'Instances']
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    ax1.set_xlabel('Year')
    ax1.set_ylabel('Annual Revenue ($)', color='tab:blue')
    ax1.plot(aws_df['Year'], aws_df['Revenue'], color='tab:blue', marker='o', label='Revenue')
    ax1.tick_params(axis='y', labelcolor='tab:blue')
    
    ax2 = ax1.twinx()
    ax2.set_ylabel('Number of Instances', color='tab:red')
    ax2.plot(aws_df['Year'], aws_df['Instances'], color='tab:red', marker='s', label='Characteristics/Instances')
    ax2.tick_params(axis='y', labelcolor='tab:red')
    
    plt.title('AWS Revenue and Service Growth (Simulated Fig 1)')
    fig.tight_layout()
    plt.savefig('fig1_growth.png')
    plt.close()

def plot_fig4_residuals(model1, model4):
    """Fig 4: Residuals vs Fitted and Normal Q-Q."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Model 1 (Linear)
    sns.residplot(x=model1.fittedvalues, y=model1.resid, lowess=True, ax=axes[0, 0], scatter_kws={'alpha': 0.5})
    axes[0, 0].set_title('Linear Model: Residuals vs Fitted')
    sm.qqplot(model1.resid, line='s', ax=axes[0, 1])
    axes[0, 1].set_title('Linear Model: Normal Q-Q')
    
    # Model 4 (Semi-log)
    sns.residplot(x=model4.fittedvalues, y=model4.resid, lowess=True, ax=axes[1, 0], scatter_kws={'alpha': 0.5})
    axes[1, 0].set_title('Semi-log Model: Residuals vs Fitted')
    sm.qqplot(model4.resid, line='s', ax=axes[1, 1])
    axes[1, 1].set_title('Semi-log Model: Normal Q-Q')
    
    plt.tight_layout()
    plt.savefig('fig4_residuals.png')
    plt.close()

def plot_fig5_aagr(at_values):
    """Fig 5: AAGR vs Moore's Law."""
    years = np.arange(2009, 2018)
    moores = [-0.5] * len(years)
    
    plt.figure(figsize=(10, 6))
    plt.plot(years, at_values, label='Cloud Depreciation (At)', marker='o')
    plt.plot(years, moores, label="Moore's Law (-50%)", linestyle='--', color='red')
    plt.xlabel('Year')
    plt.ylabel('Annual Growth Rate')
    plt.title('AAGR vs Moore\'s Law (Simulated Fig 5)')
    plt.legend()
    plt.grid(True)
    plt.savefig('fig5_aagr.png')
    plt.close()

def plot_fig7_time_impact(model4):
    """Fig 7: Impact of time dummy variables."""
    params = model4.params
    years = np.arange(2009, 2018)
    deltas = [params.get(f'd{y}', 0) for y in years]
    
    plt.figure(figsize=(10, 6))
    plt.bar(years.astype(str), deltas, color='teal')
    plt.xlabel('Year (Baseline: 2008)')
    plt.ylabel('Coefficient (Delta)')
    plt.title('Impact of Time Dummy Variables on log(Price) (Simulated Fig 7)')
    plt.savefig('fig7_time_impact.png')
    plt.close()

def plot_fig8_extrinsic(model4):
    """Fig 8: Impact of extrinsic variables."""
    extrinsic_vars = ['is_burstable', 'is_dedicated', 'is_gpu', 'global_footprint', 'free_transfer', 'collocation']
    labels = ['Burstable', 'Dedicated', 'GPU', 'Global Footprint', 'Free Transfer', 'Collocation']
    
    coeffs = [model4.params[v] for v in extrinsic_vars]
    # Premium % = (exp(coeff) - 1) * 100
    premiums = [(np.exp(c) - 1) * 100 for c in coeffs]
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x=labels, y=premiums, palette='viridis')
    plt.ylabel('Premium over Baseline (%)')
    plt.title('Impact of Extrinsic Variables (Simulated Fig 8)')
    plt.xticks(rotation=45)
    plt.savefig('fig8_extrinsic.png')
    plt.close()

def plot_fig9_csp_dist(df):
    """Fig 9: Box plot of CSPs pricing distribution."""
    plt.figure(figsize=(12, 6))
    sns.boxplot(x='CSP', y='Price', data=df)
    
    # Mark AWS median explicitly
    aws_median = df[df['CSP'] == 'AWS']['Price'].median()
    plt.axhline(aws_median, color='red', linestyle='--', label=f'AWS Median: ${aws_median:.2f}')
    
    plt.yscale('log')
    plt.title('Cloud Pricing Distribution across CSPs (Simulated Fig 9)')
    plt.legend()
    plt.savefig('fig9_csp_dist.png')
    plt.close()

def generate_all_plots(df, models, at_values):
    plot_fig1_growth(df)
    plot_fig4_residuals(models['Model 1'], models['Model 4'])
    plot_fig5_aagr(at_values)
    plot_fig7_time_impact(models['Model 4'])
    plot_fig8_extrinsic(models['Model 4'])
    plot_fig9_csp_dist(df)
    print("All plots generated and saved as PNG files.")
