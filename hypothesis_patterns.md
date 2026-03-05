# Common Hypothesis Patterns for Incident Analysis

## Pattern 1: Downstream Pressure → Backpressure → Resource Starvation ⭐⭐⭐⭐⭐

### Characteristics
- **Throughput**: Stays stable (system still processing)
- **Error Rate**: Spikes sharply
- **Latency**: Extreme long-tail (some requests stuck)
- **Root Trigger**: Downstream service anomaly (highest anomaly score)

### Evidence Chain
1. Downstream service metric anomaly (memory, CPU, latency)
2. Downstream service responds slowly
3. Upstream service threads block waiting for downstream
4. Thread pool exhaustion or resource starvation
5. Extreme long-tail latency appears
6. Accumulated delays exceed timeout thresholds

### Timeline Pattern
```
T-5min: Downstream service anomaly (root trigger)
T-4min: Upstream service latency spike (first cascade)
T-3min: Resource contention (thread blocking)
T-2min: Extreme long-tail latency appears
T-0min: Timeout incident
```

### Example
- **Root**: Ctlgo-Center memory pressure (anomaly 2316.86)
- **First Cascade**: Smart-Infer cut phase latency spike (980.71ms)
- **Mechanism**: Smart-Infer threads blocked waiting for Ctlgo-Center
- **Second Cascade**: Detection phase latency spike (2908.97ms)
- **Incident**: 685 HTTP 504 timeouts at 07:00:00

### Visual Indicators
- Downstream service has highest anomaly score
- Upstream latency spike follows downstream anomaly
- Thread pool: High active threads, low wait queue
- Consistent extreme long-tail latency (~5000ms)

---

## Pattern 2: Traffic Surge → Capacity Exhaustion ⭐⭐

### Characteristics
- **Throughput**: Increases significantly
- **Error Rate**: Increases with throughput
- **Latency**: All metrics increase simultaneously
- **Root Trigger**: External traffic spike

### Evidence Chain
1. QPS/metrics spike at incident time
2. All services show simultaneous latency increase
3. Resource utilization increases (CPU, memory)
4. System capacity exceeded
5. Errors increase proportionally with traffic

### Timeline Pattern
```
T-1min: Traffic spike begins
T-0min: Capacity exceeded, errors begin
T+1min: Errors peak
```

### Rejection Criteria
- If throughput did NOT increase, this hypothesis is likely WRONG
- If latency spike occurred BEFORE traffic increase, likely different root cause

### Visual Indicators
- QPS charts show clear spike
- All services affected simultaneously
- No clear "first" service anomaly
- Errors correlate with traffic volume

---

## Pattern 3: Capacity Collapse → Service Degradation ⭐⭐⭐

### Characteristics
- **Throughput**: Decreases (service failing to process)
- **Error Rate**: Increases as throughput decreases
- **Latency**: All requests slow (not just long-tail)
- **Root Trigger**: Service health failure

### Evidence Chain
1. Service health metrics degrade (CPU, memory, disk)
2. Service fails to process requests normally
3. Throughput decreases
4. Error rate increases
5. All latency metrics degrade

### Timeline Pattern
```
T-2min: Service health degradation
T-1min: Throughput begins decreasing
T-0min: Errors spike as service fails
```

### Distinction from Backpressure
- **Capacity Collapse**: Throughput DECREASES, all requests slow
- **Backpressure**: Throughput STABLE, some requests stuck (long-tail)

### Visual Indicators
- Service health metrics all degrading
- Throughput trend downward
- Mean latency increasing (not just P99)
- Errors across all request types

---

## Pattern 4: Resource Exhaustion → Queuing ⭐⭐⭐

### Characteristics
- **Throughput**: Stays stable initially, then may decrease
- **Error Rate**: Increases as resources exhausted
- **Latency**: Consistent long-tail as requests queue
- **Root Trigger**: Resource pool exhaustion

### Evidence Chain
1. Resource pool (CPU, memory, threads, GPU) approaches 100%
2. New requests queue waiting for resources
3. Queue depth increases
4. Latency increases as requests wait
5. Timeouts occur when wait exceeds threshold

### Timeline Pattern
```
T-5min: Resource utilization approaching limit
T-3min: Queue depth increasing
T-2min: Consistent long-tail latency
T-0min: Timeouts begin
```

### Visual Indicators
- Resource utilization metrics at or near 100%
- Queue depth metrics increasing
- Consistent long-tail latency (not random spikes)
- Wait time metrics increasing

---

## Pattern 5: Network Issues → Connection Failures ⭐⭐⭐

### Characteristics
- **Throughput**: May decrease due to failures
- **Error Rate**: Connection/network errors spike
- **Latency**: Timeout patterns (consistent timeout values)
- **Root Trigger**: Network congestion or infrastructure issue

### Evidence Chain
1. Network metrics show congestion (TX/RX spikes, packet loss)
2. Connection pool exhaustion or connection failures
3. Service-to-service calls timeout
4. Cascading errors as services can't communicate
5. Overall system degradation

### Timeline Pattern
```
T-5min: Network congestion begins
T-3min: Connection failures start
T-2min: Service-to-service calls timeout
T-0min: Cascading errors
```

### Visual Indicators
- Network TX/RX traffic anomalies
- Connection error metrics spike
- Connection pool metrics at limit
- Timeout patterns (e.g., all errors at 5s timeout)

---

## Hypothesis Evaluation Framework

### Scoring Criteria

For each hypothesis, evaluate:

1. **Anomaly Score Match** (0-3 points)
   - 3: Root trigger has highest anomaly score
   - 2: Root trigger has high anomaly score (top 3)
   - 1: Root trigger has moderate anomaly score
   - 0: Root trigger has low anomaly score

2. **Temporal Causality** (0-3 points)
   - 3: Root trigger clearly precedes cascades (5+ min gap)
   - 2: Root trigger precedes cascades (2-5 min gap)
   - 1: Root trigger slightly precedes cascades (<2 min gap)
   - 0: Root trigger occurs after cascades

3. **Pattern Match** (0-3 points)
   - 3: All characteristics match pattern perfectly
   - 2: Most characteristics match pattern
   - 1: Some characteristics match pattern
   - 0: Characteristics don't match pattern

4. **Evidence Quality** (0-3 points)
   - 3: Clear visual evidence, high confidence
   - 2: Good visual evidence, moderate confidence
   - 1: Some visual evidence, low confidence
   - 0: Poor or no visual evidence

**Total Score**: Sum of all criteria (max 12 points)

### Hypothesis Ranking
- **⭐⭐⭐⭐⭐ (10-12 points)**: Most likely root cause
- **⭐⭐⭐⭐ (7-9 points)**: Possible root cause
- **⭐⭐⭐ (4-6 points)**: Unlikely but possible
- **⭐⭐ (1-3 points)**: Very unlikely
- **⭐ (0 points)**: Reject

### Multiple Hypothesis Handling
- If multiple hypotheses score 10+, investigate if they're related (e.g., memory pressure causing network issues)
- If multiple hypotheses score 7-9, evaluate which explains more evidence
- Present top 3 hypotheses with scores and rationale

