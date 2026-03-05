#!/usr/bin/env python3
"""
Generate evidence charts for root cause analysis.
"""

import polars as pl
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import json

# Set English font
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_evidence_chart(df: pl.DataFrame, metric_name: str, timestamp_col: str, 
                          value_col: str, output_path: Path, incident_time: str,
                          peak_time: str = None, peak_value: float = None,
                          anomaly_score: float = None, title: str = None):
    """
    Create an evidence chart with incident time highlighted.
    
    Args:
        df: DataFrame with time series data
        metric_name: Name of the metric
        timestamp_col: Column name for timestamps
        value_col: Column name for values
        output_path: Output PNG file path
        incident_time: Incident time (e.g., "07:00:00")
        peak_time: Peak anomaly time (optional)
        peak_value: Peak value (optional)
        anomaly_score: Anomaly score (optional)
        title: Chart title (optional)
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Convert timestamps if needed
    if df[timestamp_col].dtype == pl.Utf8:
        # Assuming HH:MM:SS format
        times = df[timestamp_col].to_list()
        # For simplicity, use indices as x-axis
        x = range(len(times))
        values = df[value_col].to_list()
    else:
        # Already datetime
        times = df[timestamp_col].to_list()
        x = range(len(times))
        values = df[value_col].to_list()
    
    # Plot time series
    ax.plot(x, values, linewidth=2, color='#2C3E50', label=metric_name)
    ax.fill_between(x, values, alpha=0.3, color='#3498DB')
    
    # Highlight incident time
    if incident_time in times:
        incident_idx = times.index(incident_time)
        ax.axvline(x=incident_idx, color='red', linestyle='--', linewidth=2, 
                  label=f'Incident: {incident_time}')
    
    # Highlight peak time if provided
    if peak_time and peak_time in times:
        peak_idx = times.index(peak_time)
        ax.axvline(x=peak_idx, color='orange', linestyle='--', linewidth=2,
                  label=f'Peak: {peak_time}')
        if peak_value:
            ax.plot(peak_idx, peak_value, 'ro', markersize=10)
            ax.annotate(f'{peak_value:.2f}', 
                       xy=(peak_idx, peak_value),
                       xytext=(peak_idx, peak_value * 1.1),
                       fontsize=10, fontweight='bold',
                       arrowprops=dict(arrowstyle='->', color='red'))
    
    # Add anomaly score if provided
    if anomaly_score:
        ax.text(0.02, 0.98, f'Anomaly Score: {anomaly_score:.2f}',
               transform=ax.transAxes, fontsize=11, fontweight='bold',
               verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
    
    # Styling
    ax.set_title(title or f'{metric_name} - Evidence Chart', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Time', fontsize=12)
    ax.set_ylabel('Value', fontsize=12)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(loc='best', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Created evidence chart: {output_path}")


def generate_all_evidence_charts(metrics_dir: str, anomaly_results_file: str,
                                output_dir: str, incident_time: str = "07:00:00"):
    """
    Generate all evidence charts based on anomaly analysis results.
    
    Args:
        metrics_dir: Directory containing metric CSV files
        anomaly_results_file: JSON file with anomaly analysis results
        output_dir: Output directory for charts
        incident_time: Incident time
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Load anomaly results
    with open(anomaly_results_file, 'r') as f:
        anomaly_results = json.load(f)
    
    # Sort by anomaly score (descending)
    anomaly_results.sort(key=lambda x: x.get('anomaly_score', 0), reverse=True)
    
    metrics_path = Path(metrics_dir)
    
    # Generate charts for top 6 metrics (evidence)
    for i, result in enumerate(anomaly_results[:6], 1):
        metric_name = result.get('metric_name', 'unknown')
        anomaly_score = result.get('anomaly_score', 0)
        
        # Find corresponding CSV file
        csv_file = metrics_path / f"{metric_name}.csv"
        if not csv_file.exists():
            # Try alternative naming
            csv_files = list(metrics_path.glob(f"*{metric_name}*.csv"))
            if csv_files:
                csv_file = csv_files[0]
            else:
                print(f"Warning: CSV file not found for {metric_name}")
                continue
        
        # Load data
        df = pl.read_csv(csv_file)
        cols = df.columns
        
        if len(cols) < 2:
            continue
        
        timestamp_col = cols[0]
        value_col = cols[1] if len(cols) > 1 else cols[0]
        
        # Find peak time and value
        peak_idx = df[value_col].arg_max()
        peak_value = df[value_col][peak_idx]
        peak_time = df[timestamp_col][peak_idx] if df[timestamp_col].dtype == pl.Utf8 else None
        
        # Create chart
        output_file = output_path / f"evidence_{i}_{metric_name}.png"
        create_evidence_chart(
            df, metric_name, timestamp_col, value_col, output_file,
            incident_time, peak_time, peak_value, anomaly_score,
            title=f"Evidence {i}: {metric_name} (Anomaly Score: {anomaly_score:.2f})"
        )


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python generate_evidence_charts.py <metrics_dir> <anomaly_results.json> <output_dir> [incident_time]")
        sys.exit(1)
    
    metrics_dir = sys.argv[1]
    anomaly_results_file = sys.argv[2]
    output_dir = sys.argv[3]
    incident_time = sys.argv[4] if len(sys.argv) > 4 else "07:00:00"
    
    generate_all_evidence_charts(metrics_dir, anomaly_results_file, output_dir, incident_time)

