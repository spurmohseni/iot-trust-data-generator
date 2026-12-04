# WAN Failed Average Calculation Explanation

## Current Implementation

The dotted purple line labeled "WAN failed" shows the **average trust of all WAN nodes that will eventually fail**, calculated at each time step.

### WAN Failure Schedule
- **WAN-1** (index 0): Fails at step 65
- **WAN-2** (index 1): Fails at step 70

### How the Average is Calculated

The current code averages **all nodes in the `idx_failed` list** at each time step:

```python
idx_failed = [0, 1]  # WAN-1 and WAN-2 (both will eventually fail)
failed_avg = np.mean(mat_layer[:, idx_failed], axis=1)  # Average across both nodes
```

This means:

1. **Steps 0-64**: 
   - WAN-1: Normal trust (~0.7-0.8)
   - WAN-2: Normal trust (~0.7-0.8)
   - **Average**: ~0.7-0.8 (average of two normal nodes)

2. **Steps 65-69**:
   - WAN-1: **Failed** (trust drops to ~0.1-0.2)
   - WAN-2: **Still normal** (trust ~0.7-0.8)
   - **Average**: ~0.4-0.5 (mix of one failed and one normal node)

3. **Steps 70-100**:
   - WAN-1: **Failed** (trust ~0.1-0.2)
   - WAN-2: **Failed** (trust ~0.1-0.2)
   - **Average**: ~0.1-0.2 (average of two failed nodes)

## What This Means Visually

The dotted purple line shows:
- **Before step 65**: Normal trust (both nodes functioning normally)
- **Steps 65-69**: **Partial drop** (one node failed, one still normal) - this creates a "staircase" effect
- **After step 70**: **Full drop** (both nodes failed)

## Interpretation

This visualization shows the **aggregate impact** of WAN failures:
- The first failure (WAN-1 at step 65) causes a partial degradation
- The second failure (WAN-2 at step 70) causes complete degradation
- The average reflects the **cumulative effect** of multiple failures in the same layer

## Alternative Approaches

If you want a different visualization, we could:

1. **Show individual node trajectories**: Plot WAN-1 and WAN-2 separately
2. **State-conditional averaging**: Only average nodes that have already failed at each time step
3. **Event-aligned view**: Align all failures to τ=0 to show the degradation pattern

The current approach (averaging all eventual failures) is useful because it shows:
- The complete trajectory including pre-failure behavior
- The cumulative impact as multiple nodes fail
- The "staircase" pattern when failures are staggered

## Why This is Useful

This averaging approach is informative because:
- It shows the **real-world impact**: When WAN-1 fails, the system still has WAN-2, so trust doesn't drop to zero
- It demonstrates **graceful degradation**: The system degrades gradually as more nodes fail
- It reveals **failure propagation**: Multiple failures in the same layer compound the impact

The "staircase" pattern (partial drop at step 65, full drop at step 70) is actually a realistic representation of how infrastructure failures affect system trust when multiple nodes in the same layer fail at different times.

