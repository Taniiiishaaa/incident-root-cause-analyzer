# Claude Skill: Incident Root Cause Analyzer - Summary

## Overview

This Claude Skill encapsulates the complete incident root cause analysis methodology developed from the October 22nd, 2025 timeout incident analysis. It provides a systematic approach to analyzing production incidents in distributed systems.

## Skill Files

### Core Files

1. **SKILL.md** - Main skill definition
   - YAML frontmatter with metadata
   - Complete methodology instructions
   - Execution workflow
   - Examples and guidelines

2. **README.md** - Skill documentation
   - Quick start guide
   - Skill structure
   - Key features
   - Output structure

### Scripts (scripts/)

1. **analyze_metrics.py** - Anomaly detection and scoring
   - Calculates baseline vs. incident statistics
   - Computes anomaly scores using z-scores
   - Ranks metrics by anomaly score
   - Outputs JSON results

2. **generate_evidence_charts.py** - Visualization generation
   - Creates evidence charts with annotations
   - Highlights incident time windows
   - Adds anomaly scores and peak values
   - Exports PNG files

### References (references/)

1. **analysis_methodology.md** - Detailed methodology
   - Core principles (temporal causality, anomaly scores)
   - Analysis workflow (6 steps)
   - Common failure patterns
   - Evidence quality criteria

2. **hypothesis_patterns.md** - Hypothesis patterns
   - Pattern 1: Downstream Pressure → Backpressure ⭐⭐⭐⭐⭐
   - Pattern 2: Traffic Surge ⭐⭐
   - Pattern 3: Capacity Collapse ⭐⭐⭐
   - Pattern 4: Resource Exhaustion ⭐⭐⭐
   - Pattern 5: Network Issues ⭐⭐⭐
   - Hypothesis evaluation framework (scoring criteria)

## Key Methodology Components

### 1. Temporal Causality Analysis
- Root cause MUST precede cascades in time
- Build timeline: Root trigger → Cascade 1 → Cascade 2 → Incident
- Calculate time gaps between events

### 2. Anomaly Score Hierarchy
- Metrics with highest anomaly scores = most likely root triggers
- Calculate z-scores: (incident_value - baseline_mean) / baseline_std
- Scale by 100 for readability
- Rank all metrics by anomaly score

### 3. Throughput vs. Error Rate Pattern
- **Stable Throughput + Spiking Errors** = Resource Contention (backpressure)
- **Increasing Throughput + Errors** = Traffic Surge
- **Decreasing Throughput + Errors** = Capacity Collapse

### 4. Long-tail Latency Analysis
- **Consistent extreme long-tail** (~5000ms) = Resource starvation
- **Random spikes** = Transient issues or model complexity
- **Timing**: If starts AFTER first cascade → Resource starvation

### 5. Hypothesis Evaluation Framework
- Score each hypothesis on 4 criteria (0-3 points each):
  1. Anomaly Score Match (0-3)
  2. Temporal Causality (0-3)
  3. Pattern Match (0-3)
  4. Evidence Quality (0-3)
- Total: 0-12 points
- Rank: ⭐⭐⭐⭐⭐ (10-12), ⭐⭐⭐⭐ (7-9), ⭐⭐⭐ (4-6), ⭐⭐ (1-3), ⭐ (0)

## Output Structure

The skill generates:

1. **Root Cause Analysis Report** (`ROOT_CAUSE_REANALYSIS.md`)
   - Executive summary
   - Critical evidence review (5 evidence points)
   - Hypothesis evaluation
   - Root cause chain
   - Recommendations

2. **Evidence Visualizations** (6 PNG charts)
   - Evidence 1: Root trigger metric (highest anomaly score)
   - Evidence 2: First cascade point
   - Evidence 3: Second cascade point
   - Evidence 4: Resource contention pattern
   - Evidence 5: Timeline correlation
   - Evidence 6: Network traffic anomaly

3. **Fault Evolution Diagram** (`fault_evolution_path.md`)
   - Mermaid diagrams (multiple views)
   - Timeline view (Gantt chart)
   - Component interaction view
   - Sequence diagram

4. **Evidence Index** (`root_cause_evidence/README.md`)
   - Evidence index with descriptions
   - Chart references
   - Data points summary
   - Evidence chain explanation

## Example Analysis Flow

### Scenario: 685 HTTP 504 Gateway Timeout errors at 07:00:00

**Phase 1: Data Collection**
- Load metrics for 06:30-07:30 window
- Extract key fields: timestamp, service, latency, error codes
- Normalize timestamps

**Phase 2: Anomaly Detection**
- Calculate baseline stats (06:00-06:30)
- Compute anomaly scores for incident period (06:55-07:05)
- Find highest anomaly score: Ctlgo-Center memory (2316.86)

**Phase 3: Root Cause Hypothesis**
- Evidence 1: Throughput stable → NOT traffic surge
- Evidence 2: Ctlgo-Center memory anomaly score 2316.86 (highest)
- Evidence 3: Cut phase latency spike at 06:55:00 (980.71ms)
- Evidence 4: Detection phase latency spike at 06:56:00 (2908.97ms)
- Evidence 5: Timeline: 06:55:00 → 06:56:00 → 07:00:00

**Hypothesis**: Ctlgo-Center memory pressure → Backpressure → Resource starvation ⭐⭐⭐⭐⭐
- Anomaly Score Match: 3 (highest score)
- Temporal Causality: 3 (5 minutes before incident)
- Pattern Match: 3 (perfect match)
- Evidence Quality: 3 (clear visual evidence)
- **Total Score: 12/12** → ⭐⭐⭐⭐⭐

**Phase 4: Visualization**
- Generate 6 evidence charts
- Create Mermaid diagrams
- Build fault evolution timeline

**Phase 5: Report Generation**
- Executive summary
- Detailed evidence review
- Root cause chain
- Recommendations

## Usage Instructions

1. **Load the skill** in Claude Code
2. **Provide incident context**:
   - Incident time window (e.g., "07:00:00 ± 30 seconds")
   - Metrics directory (CSV files)
   - Baseline period (e.g., "06:00:00 - 06:30:00")
3. **Run analysis**: Claude will follow the methodology
4. **Review outputs**: Check reports and visualizations
5. **Validate**: Verify evidence chain and hypotheses

## Key Insights from Real Analysis

From the October 22nd, 2025 incident:

1. **Root Trigger**: Ctlgo-Center memory pressure (anomaly score 2316.86 - highest)
2. **First Cascade**: Cut phase bottleneck (peak at 06:55:00 - 5 minutes before incident)
3. **Mechanism**: Thread pool blocking → GPU/CPU resource starvation
4. **Second Cascade**: Detection phase latency spike (peak at 06:56:00 - 4 minutes before incident)
5. **Extreme Long-tail**: Consistent ~5000ms requests (from 06:57:00 - classic resource starvation pattern)
6. **Incident**: Accumulated delays exceed 8.6s timeout threshold (685 HTTP 504 errors at 07:00:00)

## Skills Needed

- Python scripting (polars, matplotlib)
- Statistical analysis (z-scores, percentiles)
- Data visualization (charts, Mermaid diagrams)
- Hypothesis testing (evidence-based reasoning)
- Report writing (Markdown, technical writing)

## License

MIT

## Version

1.0.0

