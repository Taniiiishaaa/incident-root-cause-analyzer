# Root Cause Analysis Methodology

## Core Principles

### 1. Temporal Causality
The root cause must occur BEFORE cascading effects in time. Always verify:
- Which anomaly occurred first?
- What is the time gap between root trigger and incident?
- Does the timeline support the causal chain?

### 2. Anomaly Score Hierarchy
Metrics with the highest anomaly scores are the most likely root triggers. Compare:
- All metric anomaly scores at incident time
- Baseline vs. incident-time values
- Z-scores or IQR-based outlier detection

### 3. Throughput vs. Error Rate Pattern

**Pattern A: Stable Throughput + Spiking Errors** = Resource Contention
- System can still process requests
- Some requests get stuck (long-tail latency)
- Indicates: Backpressure, thread blocking, resource starvation

**Pattern B: Increasing Throughput + Errors** = Traffic Surge
- More requests arriving
- System capacity exceeded
- Indicates: Need for scaling or rate limiting

**Pattern C: Decreasing Throughput + Errors** = Capacity Collapse
- System failing to process requests
- Service degradation or failure
- Indicates: Service health issue, infrastructure problem

### 4. Long-tail Latency Analysis

**Consistent Extreme Long-tail** (~5000ms consistently):
- Indicates: Resource starvation, queuing
- Pattern: Some requests wait while others proceed normally
- Root cause: Resource contention, thread blocking

**Random Spikes**:
- Indicates: Transient issues, model complexity
- Pattern: Unpredictable latency spikes
- Root cause: Variable processing, transient failures

**Timing of Long-tail**:
- If starts AFTER first cascade → Resource starvation (blocked threads holding resources)
- If starts WITH first issue → Concurrent resource exhaustion

## Analysis Workflow

### Step 1: Incident Window Definition
- Identify incident time window (e.g., 07:00:00 ± 30 seconds)
- Define baseline period (e.g., 06:00:00 - 06:30:00)
- Set analysis window (e.g., 06:30:00 - 07:30:00)

### Step 2: Metric Collection
Collect metrics for:
- Throughput (QPS, requests/sec)
- Error rates (errors/sec, error percentage)
- Latency metrics (P50, P95, P99, mean, max)
- Resource metrics (CPU, memory, thread pool, GPU)
- Network metrics (TX/RX traffic, connection counts)

### Step 3: Anomaly Detection
For each metric:
1. Calculate baseline statistics (mean, std, percentiles)
2. Compute anomaly score at incident time
3. Rank by anomaly score (highest = most likely root trigger)

Anomaly Score Calculation:
```python
z_score = (incident_value - baseline_mean) / baseline_std
anomaly_score = abs(z_score) * 100  # Scale for readability
```

### Step 4: Timeline Correlation
1. Align all metrics by timestamp
2. Identify first anomaly (earliest timestamp)
3. Build sequence: Root trigger → Cascade 1 → Cascade 2 → Incident
4. Calculate time gaps between events

### Step 5: Hypothesis Generation

**Hypothesis 1: Downstream Pressure → Backpressure** ⭐⭐⭐⭐⭐
- Highest likelihood for cascading failures
- Pattern: Downstream service anomaly → Upstream latency → Resource starvation
- Evidence needed:
  - Downstream service has highest anomaly score
  - Downstream anomaly occurs BEFORE upstream issues
  - Upstream shows resource contention (thread blocking)

**Hypothesis 2: Traffic Surge** ⭐⭐
- Pattern: Simultaneous throughput increase + latency increase
- Evidence needed:
  - QPS spike at incident time
  - All services affected simultaneously
- Rejection criteria: If throughput didn't increase, reject

**Hypothesis 3: Resource Exhaustion** ⭐⭐⭐
- Pattern: Resources fully utilized, requests queue
- Evidence needed:
  - CPU/memory/thread pool at 100%
  - Long queue wait times
  - Consistent long-tail latency

### Step 6: Evidence Chain Construction

Build causal chain with evidence:
```
Root Trigger (Evidence 1)
  ↓ [Time gap: X minutes]
First Cascade (Evidence 2)
  ↓ [Resource contention]
Resource Starvation (Evidence 4)
  ↓ [Time gap: Y minutes]
Second Cascade (Evidence 3)
  ↓ [Accumulated delays]
Incident (Evidence 5)
```

Each step must have:
- Metric name and value
- Timestamp
- Anomaly score
- Visual evidence (chart)

### Step 7: Validation
Verify:
1. Temporal causality (root cause precedes cascades)
2. Anomaly score hierarchy (root trigger has highest score)
3. Pattern matches hypothesis (throughput stable = backpressure)
4. Timeline gaps are reasonable (e.g., 5-minute cascade is plausible)

## Common Failure Patterns

### Pattern 1: Memory Pressure → GC Pause → Backpressure
- Root: Memory usage anomaly (high score)
- Mechanism: GC pauses slow down service responses
- Cascade: Downstream requests wait, threads block
- Symptoms: Stable throughput, extreme long-tail latency

### Pattern 2: Thread Pool Exhaustion
- Root: Thread pool maxed out
- Mechanism: All threads blocked waiting for downstream
- Cascade: New requests queue indefinitely
- Symptoms: High active threads, zero wait queue, extreme latency

### Pattern 3: Network Congestion
- Root: Network bandwidth saturation
- Mechanism: Packet loss, retransmission, backlog
- Cascade: Service-to-service calls timeout
- Symptoms: High TX traffic, connection timeouts, cascading errors

### Pattern 4: Database Connection Pool Exhaustion
- Root: DB connection pool maxed
- Mechanism: All connections in use, new requests wait
- Cascade: Service threads block waiting for DB
- Symptoms: DB connection pool metrics, thread blocking

## Evidence Quality Criteria

Good Evidence:
- ✅ High anomaly score (statistically significant)
- ✅ Temporal precedence (occurs before cascades)
- ✅ Clear visual pattern (obvious in charts)
- ✅ Supports causal chain (explains cascades)

Poor Evidence:
- ❌ Low anomaly score (within normal variation)
- ❌ Occurs after incident (effect, not cause)
- ❌ No clear pattern (noisy data)
- ❌ Doesn't explain cascades (unrelated metric)

## Root Cause Statement Template

```
Root Cause: [Service] [Metric] anomaly triggered [Mechanism], 
causing [First Cascade] which led to [Second Cascade] through 
[Resource Contention Pattern], ultimately resulting in 
[Incident Type] at [Time].

Evidence:
1. [Evidence 1]: [Metric] anomaly score [Value] at [Time] (highest)
2. [Evidence 2]: [First cascade metric] peak at [Time] ([Value])
3. [Evidence 3]: [Second cascade metric] peak at [Time] ([Value])
4. [Evidence 4]: [Resource contention pattern] from [Time] to [Time]
5. [Evidence 5]: [Incident] at [Time] ([Count] errors)

Timeline: [Root trigger time] → [Cascade 1 time] → [Cascade 2 time] → [Incident time]
Time gaps: [X] minutes, [Y] minutes, [Z] minutes
```

