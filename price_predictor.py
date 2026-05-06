import numpy as np
import pandas as pd
from scipy import stats
from sklearn.model_selection import KFold
import statsmodels.api as sm

def predict_price(model, input_features, is_log_model=True):
    """
    Predicts price for a sample instance using Equation 19/20 logic.
    Incorporates Smearing Factor for bias correction in log-models.
    """
    prediction = model.get_prediction(input_features)
    pred_summary = prediction.summary_frame(alpha=0.05)
    
    if is_log_model:
        # Duan's Smearing Factor adjustment for log-linear bias
        residuals = model.resid
        smearing_factor = np.mean(np.exp(residuals))
        
        pred_price = np.exp(pred_summary['mean'].values[0]) * smearing_factor
        ci_lower = np.exp(pred_summary['obs_ci_lower'].values[0]) * smearing_factor
        ci_upper = np.exp(pred_summary['obs_ci_upper'].values[0]) * smearing_factor
    else:
        pred_price = pred_summary['mean'].values[0]
        ci_lower = pred_summary['obs_ci_lower'].values[0]
        ci_upper = pred_summary['obs_ci_upper'].values[0]
    
    # Always ensure positive price
    pred_price = max(0.001, pred_price)
    ci_lower = max(0.001, ci_lower)
    ci_upper = max(0.001, ci_upper)
        
    return {
        'Predicted Price': pred_price,
        'CI Lower': ci_lower,
        'CI Upper': ci_upper
    }

def calculate_accuracy(model, df, is_log_model=True):
    """
    Reports accuracy percentage.
    For log models: Accuracy = 100 * (1 - Median APE), capped at [0, 99.9].
    For linear models (Model 1): Use Coefficient of Variation Accuracy = R² * 100,
    which is always interpretable and non-negative.
    """
    y_true = df['Price']
    
    if is_log_model:
        # Calculate Smearing Factor from training residuals
        residuals = model.resid
        smearing_factor = np.mean(np.exp(residuals))
        
        X = model.model.exog
        y_pred_log = model.predict(X)
        y_pred = np.exp(y_pred_log) * smearing_factor
        y_pred = np.clip(y_pred, 1e-6, None)
        
        # Median APE is robust to outliers
        ape = np.abs((y_true - y_pred) / y_true)
        mape = np.median(ape)
        accuracy = (1 - mape) * 100
    else:
        # For simple linear OLS, use R² as accuracy proxy
        # It is always in [0,1] and directly interpretable
        accuracy = model.rsquared * 100
    
    return round(max(0.0, min(99.9, accuracy)), 2)

def run_kfold_cv(df, exog_names, is_log_model=True, n_splits=5):
    """
    Performs K-Fold Cross Validation to prove model robustness.
    Returns the mean accuracy and standard deviation across all folds.
    """
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
    accuracies = []
    
    # We must drop 'const' from exog_names if it's there so we can cleanly select from df
    features = [col for col in exog_names if col != 'const']
    
    # Filter df to only keep rows with valid features
    df_cv = df.dropna(subset=features + ['Price'])
    if is_log_model:
        df_cv = df_cv.copy()
        df_cv['log_Price'] = np.log(df_cv['Price'])
        target_col = 'log_Price'
    else:
        target_col = 'Price'
        
    X = sm.add_constant(df_cv[features])
    y = df_cv[target_col]
    
    for train_index, test_index in kf.split(X):
        X_train, X_test = X.iloc[train_index], X.iloc[test_index]
        y_train, y_test = y.iloc[train_index], y.iloc[test_index]
        
        # Train model
        fold_model = sm.OLS(y_train, X_train).fit()
        
        # Predict on test set
        if is_log_model:
            residuals = fold_model.resid
            smearing_factor = np.mean(np.exp(residuals))
            y_pred_log = fold_model.predict(X_test)
            y_pred = np.exp(y_pred_log) * smearing_factor
            y_true = np.exp(y_test)
        else:
            y_pred = fold_model.predict(X_test)
            y_true = y_test
            
        # Calculate accuracy for this fold
        mape = np.mean(np.abs((y_true - y_pred) / y_true))
        acc = (1 - mape) * 100
        accuracies.append(acc)
        
    return np.mean(accuracies), np.std(accuracies)

if __name__ == "__main__":
    from data_generator import generate_cloud_data
    from hedonic_models import run_hedonic_models
    import statsmodels.api as sm
    
    df = generate_cloud_data()
    models = run_hedonic_models(df)
    model4 = models['Model 4']
    
    # Sample m4.10xlarge equivalent
    # RAM=160, vCPU=40, Storage=0, Network=6
    # For simplicity, we use the model's feature names
    sample_data = {
        'const': 1,
        'RAM': 160,
        'vCPU': 40,
        'Storage': 0,
        'Network': 6,
        'is_burstable': 0,
        'is_dedicated': 0,
        'is_gpu': 0,
        'global_footprint': 1,
        'free_transfer': 1,
        'collocation': 0
    }
    # Add dummy variables for year (e.g., 2017)
    for y in range(2009, 2018):
        sample_data[f'd{y}'] = 1 if y == 2017 else 0
        
    sample_df = pd.DataFrame([sample_data])
    # Ensure column order matches model exog
    sample_df = sample_df[model4.model.exog_names]
    
    pred = predict_price(model4, sample_df)
    print(f"Prediction: {pred}")
    print(f"Accuracy: {calculate_accuracy(model4, df):.2f}%")
