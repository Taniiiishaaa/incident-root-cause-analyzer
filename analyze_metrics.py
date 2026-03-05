#!/usr/bin/env python3
"""
Anomaly detection and scoring for root cause analysis.
"""

import polars as pl
from pathlib import Path
import json
from datetime import datetime
import numpy as np

def calculate_anomaly_scores(df: pl.DataFrame, metric_col: str, timestamp_col: str, 
                             baseline_start: str, baseline_end: str, 
                             incident_start: str, incident_end: str) -> pl.DataFrame:
    """
    Calculate anomaly scores for metrics.
    
    Args:
        df: DataFrame with metrics data
        metric_col: Column name for metric values
        timestamp_col: Column name for timestamps
        baseline_start: Start time for baseline period (e.g., "06:00:00")
        baseline_end: End time for baseline period (e.g., "06:30:00")
        incident_start: Start time for incident period (e.g., "06:55:00")
        incident_end: End time for incident period (e.g., "07:05:00")
    
    Returns:
        DataFrame with anomaly scores and statistics
    """
    # Filter baseline period
    baseline_df = df.filter(
        (pl.col(timestamp_col) >= baseline_start) & 
        (pl.col(timestamp_col) < baseline_end)
    )
    
    # Filter incident period
    incident_df = df.filter(
        (pl.col(timestamp_col) >= incident_start) & 
        (pl.col(timestamp_col) < incident_end)
    )
    
    # Calculate baseline statistics
    baseline_stats = baseline_df.select([
        pl.col(metric_col).mean().alias('baseline_mean'),
        pl.col(metric_col).std().alias('baseline_std'),
        pl.col(metric_col).quantile(0.5).alias('baseline_p50'),
        pl.col(metric_col).quantile(0.95).alias('baseline_p95'),
        pl.col(metric_col).quantile(0.99).alias('baseline_p99'),
    ])
    
    # Calculate incident period statistics
    incident_stats = incident_df.select([
        pl.col(metric_col).mean().alias('incident_mean'),
        pl.col(metric_col).max().alias('incident_max'),
        pl.col(metric_col).quantile(0.5).alias('incident_p50'),
        pl.col(metric_col).quantile(0.95).alias('incident_p95'),
        pl.col(metric_col).quantile(0.99).alias('incident_p99'),
    ])
    
    # Calculate anomaly scores
    baseline_mean = baseline_stats['baseline_mean'][0]
    baseline_std = baseline_stats['baseline_std'][0]
    
    # Z-score based anomaly score
    if baseline_std > 0:
        z_score_max = abs((incident_stats['incident_max'][0] - baseline_mean) / baseline_std)
        z_score_mean = abs((incident_stats['incident_mean'][0] - baseline_mean) / baseline_std)
        z_score_p99 = abs((incident_stats['incident_p99'][0] - baseline_stats['baseline_p99'][0]) / baseline_std)
        
        # Use maximum of z-scores, scale by 100 for readability
        anomaly_score = max(z_score_max, z_score_mean, z_score_p99) * 100
    else:
        anomaly_score = 0.0
    
    # Combine results
    result = pl.DataFrame({
        'metric': [metric_col],
        'baseline_mean': [baseline_mean],
        'baseline_std': [baseline_std],
        'baseline_p99': [baseline_stats['baseline_p99'][0]],
        'incident_mean': [incident_stats['incident_mean'][0]],
        'incident_max': [incident_stats['incident_max'][0]],
        'incident_p99': [incident_stats['incident_p99'][0]],
        'anomaly_score': [anomaly_score],
        'baseline_window': [f"{baseline_start} - {baseline_end}"],
        'incident_window': [f"{incident_start} - {incident_end}"],
    })
    
    return result


def analyze_all_metrics(metrics_dir: str, output_file: str, 
                       baseline_start: str = "06:00:00", baseline_end: str = "06:30:00",
                       incident_start: str = "06:55:00", incident_end: str = "07:05:00"):
    """
    Analyze all metrics files in a directory and calculate anomaly scores.
    
    Args:
        metrics_dir: Directory containing CSV files with metrics
        output_file: Output JSON file path for results
        baseline_start: Start time for baseline
        baseline_end: End time for baseline
        incident_start: Start time for incident window
        incident_end: End time for incident window
    """
    metrics_path = Path(metrics_dir)
    results = []
    
    # Find all CSV files
    csv_files = list(metrics_path.glob("*.csv"))
    
    for csv_file in csv_files:
        try:
            df = pl.read_csv(csv_file)
            
            # Identify metric and timestamp columns
            # Assuming format: timestamp, value columns
            cols = df.columns
            if len(cols) < 2:
                continue
            
            timestamp_col = cols[0]  # First column is timestamp
            metric_col = cols[1] if len(cols) > 1 else cols[0]  # Second column is metric
            
            # Calculate anomaly scores
            result = calculate_anomaly_scores(
                df, metric_col, timestamp_col,
                baseline_start, baseline_end,
                incident_start, incident_end
            )
            
            # Add file name
            result = result.with_columns([
                pl.lit(csv_file.stem).alias('metric_name')
            ])
            
            results.append(result)
            
        except Exception as e:
            print(f"Error processing {csv_file}: {e}")
            continue
    
    # Combine all results
    if results:
        all_results = pl.concat(results)
        
        # Sort by anomaly score (descending)
        all_results = all_results.sort('anomaly_score', descending=True)
        
        # Save to JSON
        results_dict = all_results.to_dicts()
        with open(output_file, 'w') as f:
            json.dump(results_dict, f, indent=2, default=str)
        
        print(f"Anomaly analysis complete. Results saved to {output_file}")
        print(f"\nTop 5 highest anomaly scores:")
        for i, row in enumerate(all_results.head(5).iter_rows(named=True), 1):
            print(f"{i}. {row['metric_name']}: {row['anomaly_score']:.2f}")
        
        return all_results
    else:
        print("No valid metrics files found")
        return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python analyze_metrics.py <metrics_dir> <output_json> [baseline_start] [baseline_end] [incident_start] [incident_end]")
        sys.exit(1)
    
    metrics_dir = sys.argv[1]
    output_file = sys.argv[2]
    baseline_start = sys.argv[3] if len(sys.argv) > 3 else "06:00:00"
    baseline_end = sys.argv[4] if len(sys.argv) > 4 else "06:30:00"
    incident_start = sys.argv[5] if len(sys.argv) > 5 else "06:55:00"
    incident_end = sys.argv[6] if len(sys.argv) > 6 else "07:05:00"
    
    analyze_all_metrics(metrics_dir, output_file, baseline_start, baseline_end, incident_start, incident_end)

