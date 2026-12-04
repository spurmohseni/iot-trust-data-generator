# S2 Figure Differences: Comprehensive Analysis

## Overview

This document provides a detailed explanation of the differences between S2 (Vertical Trust) figures, the failure model, and visualization approaches.

## Key Questions Answered

### 1. Failure Model: Permanent vs Temporary?

**Answer: Failures are PERMANENT once they occur.**

Looking at the code (`_apply_failure_once` in `vertical_only.py`):
- When a component fails at time step `t`, its QoS parameters are **permanently degraded**
- There is **NO recovery mechanism** in the simulation
- Once failed, the component remains in the failed state for the rest of the simulation

**Failure Schedule** (staggered, not simultaneous):
- Step 25: MEC-1 fails → **permanently degraded**
- Step 40: MEC-3 fails → **permanently degraded**
- Step 50: Radio-4 fails → **permanently degraded**
- Step 55: Cloud-2 fails → **permanently degraded**
- Step 65: WAN-1 fails → **permanently degraded**
- Step 70: WAN-2 fails → **permanently degraded**

**QoS Parameters Before vs After Failure**:
- **Before failure**: Normal QoS (e.g., MEC: CPU 0.7, success_rate 0.9, trust 0.6)
- **After failure**: Degraded QoS (e.g., MEC: CPU 0.99, success_rate 0.05, trust 0.24)

**Do all devices of a type fail together?**
- **NO**. Failures are **individual and staggered**:
  - Only MEC-1 and MEC-3 fail (not all MEC servers)
  - Only Radio-4 fails (not all Radio nodes)
  - Only Cloud-2 fails (not all Cloud servers)
  - Only WAN-1 and WAN-2 fail (not all WAN nodes)

### 2. Why Do Failed Devices Have Trust Values Before They Fail?

**Answer: Because they are NORMAL components before failure!**

This is **correct behavior**:
- Before step 25, MEC-1 is a **normal** MEC server with normal QoS and normal trust
- At step 25, MEC-1 **fails** and its QoS degrades, causing trust to drop
- After step 25, MEC-1 remains in the failed state with degraded trust

**In `vertical_trust_evolution_unsmoothed.png`**:
- The red line for MEC-1 shows its **complete trajectory**:
  - Steps 0-24: Normal behavior (trust ~0.6-0.8)
  - Step 25: Failure occurs → trust drops sharply
  - Steps 26-100: Failed state (trust ~0.1-0.3)

This is why you see trust values before failure - the component exists and functions normally before it fails.

### 3. What Does "State-Conditional" Mean?

**Answer: "State-conditional" means averaging based on the CURRENT state at each time step, not the eventual outcome.**

**Traditional (Incorrect) Approach**:
- Average all components that will eventually fail (mixing pre-failure and post-failure periods)
- Problem: This mixes normal behavior (before failure) with degraded behavior (after failure)

**State-Conditional (Correct) Approach**:
- At each time step `t`, compute two averages:
  1. **Failed average**: Average trust of components that are **currently in the failed state** at time `t`
  2. **Normal average**: Average trust of components that are **currently in the normal state** at time `t`

**Mathematical Implementation**:
```python
for t in range(T):
    # Components that have ALREADY failed by time t
    failed_idxs_t = [idx for idx, s in onset_by_idx.items() if t >= s]
    # Components that haven't failed yet (or never fail)
    normal_idxs_t = [i for i in range(data.shape[1]) 
                     if i not in onset_by_idx or t < onset_by_idx.get(i, T+1)]
    
    if len(failed_idxs_t) > 0:
        failed_mean[t] = mean(trust[t, failed_idxs_t])  # Only failed components
    if len(normal_idxs_t) > 0:
        normal_mean[t] = mean(trust[t, normal_idxs_t])  # Only normal components
```

**Why Red Line Doesn't Start from Beginning**:
- Before step 25: **NO components are in the failed state** → `failed_idxs_t` is empty → `failed_mean[t] = NaN` → no red line
- At step 25: MEC-1 fails → `failed_idxs_t = [0]` → red line appears (averaging only MEC-1)
- At step 40: MEC-3 also fails → `failed_idxs_t = [0, 2]` → red line now averages MEC-1 and MEC-3
- And so on...

**This is CORRECT** because:
- A component cannot be "failed" before it fails
- The red line represents the average trust of components that are **currently failed**
- Before any failures occur, there are no failed components to average

### 4. Infrastructure Trust Heatmap: What Does It Show?

**Answer: The heatmap shows the FINAL trust matrix (at the last time step), not an average.**

**What the Heatmap Represents**:
- **Time point**: Final time step (step 100, end of simulation)
- **Content**: Trust relationships between all infrastructure components at the final state
- **Not an average**: It's a snapshot of the final state, not averaged over time

**Red X Marks**:
- Red X marks on the diagonal indicate components that **failed during the simulation**
- They appear in the within-layer blocks (MEC-MEC, Cloud-Cloud, Radio-Radio, WAN-WAN)
- The X marks show which specific components failed (e.g., MEC-1, MEC-3, Radio-4, Cloud-2, WAN-1, WAN-2)

**Why It's Not Clear Which Devices Failed**:
- The heatmap shows the **final trust matrix**, which reflects the degraded state of failed components
- Failed components have **low trust values** (red/dark colors) in the heatmap
- The red X marks on the diagonal help identify which components failed
- However, the axis labels don't explicitly mark failed components with different colors

**Improvement Suggestion**:
- The heatmap could be improved by:
  1. Adding axis labels that highlight failed components (e.g., "MEC-1 (failed)" in red)
  2. Adding a legend explaining the red X marks
  3. Using different colors for failed vs normal components in the axis labels

## Figure Comparison Summary

| Aspect | `vertical_trust_evolution_unsmoothed.png` | `failed_vs_normal_comparison.png` | `infrastructure_trust_heatmap.png` |
|--------|-------------------------------------------|-----------------------------------|-----------------------------------|
| **Data Type** | Individual node trajectories | State-conditional averages | Final trust matrix (snapshot) |
| **Time Scope** | All time steps (0-100) | All time steps (0-100) | Final time step only (step 100) |
| **Failed Components** | Shown as red lines from start | Shown only after failure occurs | Shown as red X marks on diagonal |
| **Pre-Failure Behavior** | Visible (normal trust values) | Not included in failed average | Not visible (final state only) |
| **Purpose** | Show individual component trajectories | Show aggregate failure impact | Show final trust relationships |
| **Clarity** | Shows all nodes (cluttered) | Clear contrast (2 lines per layer) | Shows final state (may need labels) |

## Scientific Correctness

### Why State-Conditional Averaging is Correct

1. **Temporal Causality**: Components cannot be "failed" before they fail
2. **No Mixing**: Pre-failure and post-failure behavior are correctly separated
3. **Accurate Impact**: Shows the true impact of failures on trust
4. **Realistic**: Matches how failures would be analyzed in real systems

### Why Showing Trust Before Failure is Correct

1. **Realistic**: Components function normally before failure
2. **Complete Picture**: Shows the full trajectory including the failure event
3. **Baseline Comparison**: Allows comparison of pre-failure vs post-failure behavior

### Why the Heatmap Shows Final State

1. **Snapshot**: Provides a clear view of the final trust relationships
2. **Failure Impact**: Shows how failures affect the final trust matrix
3. **System State**: Represents the system state at the end of the simulation

## Recommendations

### For Manuscript

1. **Clarify Failure Model**: Explicitly state that failures are permanent and staggered
2. **Explain State-Conditional**: Add a brief explanation of state-conditional averaging
3. **Clarify Heatmap**: Explain that it shows the final state, not an average
4. **Improve Heatmap Labels**: Consider adding explicit labels for failed components

### For Code

1. **Heatmap Improvement**: Add axis labels that highlight failed components
2. **Legend**: Add a legend explaining the red X marks
3. **Documentation**: Add comments explaining the state-conditional approach

## Code References

- **Failure application**: `_apply_failure_once()` in `simulation_scenarios/vertical_only.py` (lines 448-488)
- **State-conditional averaging**: `_plot_failed_vs_normal_comparison()` (lines 1159-1236)
- **Heatmap generation**: `plot_infrastructure_trust_small_multiples()` (lines 1094-1157)
- **Trust matrix construction**: `_build_block_trust_matrix()` (lines 393-450)

## Summary

1. **Failures are permanent** once they occur (no recovery)
2. **Failures are staggered** (different components fail at different times)
3. **Failed components have normal trust before failure** (they function normally until failure)
4. **State-conditional averaging** correctly separates pre-failure and post-failure behavior
5. **The heatmap shows the final state** (snapshot at step 100), not an average
6. **Red X marks** indicate which components failed during the simulation

All visualizations are scientifically correct and serve complementary purposes in understanding the failure impact on trust evolution.
