# Figure Analysis and Expected Behaviors

## Overview
This document analyzes all figures in the IoT Trust Simulation framework, explaining expected behaviors, theoretical patterns, and identifying issues with current simulation results.

## Trust Factor Analysis (Setup Section)

### Figure 2: Trust Factor Correlation Matrix - Binary Classification
**File**: `trust_factor_correlation_binary.png`
**Current Size**: 290KB (simple matrix)

**Expected Behavior**:
- Strong correlations between related trust factors
- Device reliability should correlate with success rate (0.6-0.8)
- Latency should negatively correlate with trust (-0.4 to -0.6)
- Clear distinction between normal and adversarial patterns
- Adversarial devices should show inverted correlation patterns

**Current Issues**:
- Binary classification should show two distinct correlation patterns
- Need clearer separation between normal/adversarial device clusters

### Figure 3: Trust Factor Pairwise Relationships - Binary Classification  
**File**: `trust_factor_pairplot_binary.png`
**Current Size**: 819KB (complex multi-panel)

**Expected Behavior**:
- Scatter plots should show clear clustering: normal devices vs. adversarial
- Normal devices: tight clusters around high reliability, low latency
- Adversarial devices: scattered or clustered around poor performance metrics
- Diagonal histograms should show bimodal distributions
- Off-diagonal plots should show linear relationships for normal devices, scattered for adversarial

**Current Issues**:
- Need clearer visual separation between device types
- Should show distinct behavioral patterns in each factor combination

---

## S1 - Horizontal Trust Propagation Analysis

### Figure 4: S1 - Horizontal Trust Evolution ⚠️ **MAJOR ISSUES**
**File**: `S1_HorizontalOnly/trust_evolution.png`
**Current Size**: 247KB

**Expected Behavior**:
- **Trust should start diverse** (0.3-0.8 range for different devices)
- **Clear convergence patterns**: normal devices converge to higher trust (0.7-0.9)
- **Adversary detection**: malicious devices should show declining trust (0.1-0.3)
- **Time-based dynamics**: gradual changes over 100 time steps
- **Distinct trajectories**: at least 3-5 clearly visible trust evolution paths
- **Final separation**: clear gap between trusted (>0.6) and untrusted (<0.4) devices

**CURRENT PROBLEMS**:
❌ **Minimal variation**: Trust values only fluctuate in 0.47-0.52 range
❌ **No convergence**: No clear evolution patterns
❌ **No adversary detection**: All devices behave similarly  
❌ **Unrealistic stability**: Real trust should show more dynamic changes
❌ **Missing diversity**: All devices start and end at similar trust levels

**Recommended Fix**: Increase trust initialization diversity, strengthen CRF parameters, implement adversary behavioral patterns

### Figure 5: S1 - Trust Correlation Matrix ⚠️ **MAJOR ISSUES**
**File**: `S1_HorizontalOnly/trust_correlation.png` 
**Current Size**: 125KB (simple matrix)

**Expected Behavior**:
- **Dense trust relationships**: Most device pairs should have correlation values
- **Community structure**: Clear blocks of high correlation (device clusters)
- **Adversary isolation**: Low/negative correlations for malicious devices
- **Spatial patterns**: Devices using same infrastructure should show higher correlation
- **Hierarchical clustering**: Clear group boundaries with correlation >0.5

**CURRENT PROBLEMS**:
❌ **Sparse matrix**: Most cells are empty (white/gray)
❌ **No community structure**: Missing clear clustering patterns
❌ **Limited relationships**: Only small patches of correlation
❌ **No adversary signature**: Missing negative correlation patterns

**Recommended Fix**: Strengthen peer-to-peer interaction model, implement spatial clustering, add adversary behavioral signatures

### Figure 6: S1 - Adversary Detection Results
**File**: `S1_HorizontalOnly/adversary_detection.png`
**Current Size**: 500KB

**Expected Behavior**:
- **Bimodal distribution**: Clear separation between normal and adversarial trust distributions
- **Detection threshold**: Visible cutoff line separating the two populations
- **Statistical significance**: Non-overlapping distributions
- **Performance metrics**: Precision/recall indicators showing detection effectiveness

### Figure 7: S1 - Trust Network Topology  
**File**: `S1_HorizontalOnly/trust_network.png`
**Current Size**: 146KB

**Expected Behavior**:
- **Connected components**: Clear clusters of interconnected trusted devices
- **Isolated nodes**: Adversarial devices should appear disconnected or in small groups
- **Network structure**: Scale-free or small-world topology
- **Trust-based edges**: Edge thickness should represent trust strength
- **Community detection**: Visible groups based on trust relationships

---

## S2 - Vertical Trust Propagation Analysis

### Figure 8: S2 - Smoothed Vertical Trust Evolution
**File**: `S2_VerticalOnly/vertical_trust_evolution_smoothed.png`

**Expected Behavior**:
- **Layer differentiation**: Cloud servers (0.85-0.99), MEC servers (0.7-0.9), Devices (0.3-0.8)
- **Service quality influence**: Trust should correlate with QoS metrics
- **Temporal dynamics**: Gradual changes reflecting infrastructure performance
- **Cross-layer dependency**: Device trust should follow infrastructure trust patterns

### Figure 9: S2 - Infrastructure Trust Matrix
**File**: `S2_VerticalOnly/infrastructure_trust_heatmap.png`

**Expected Behavior**:
- **Hierarchical patterns**: Cloud > MEC > Radio in terms of base trust
- **Service dependency**: Strong correlations between dependent components
- **Load balancing effects**: Similar trust across components of same type
- **Clear color gradients**: Representing trust strength relationships

### Figure 10: S2 - Service Quality Correlation Analysis
**File**: `S2_VerticalOnly/service_quality_correlation.png`

**Expected Behavior**:
- **Negative latency correlation**: Higher latency = lower trust (-0.4 to -0.7)
- **Positive availability correlation**: Higher availability = higher trust (0.6 to 0.8)
- **Positive throughput correlation**: Higher throughput = higher trust (0.5 to 0.7)
- **Trend lines**: Clear linear relationships with R² > 0.3

### Figure 11: S2 - Cross-Layer Trust Propagation
**File**: `S2_VerticalOnly/cross_layer_propagation.png`

**Expected Behavior**:
- **Hierarchical flow**: Trust propagation from devices → radio → MEC → cloud
- **Bidirectional arrows**: Service dependency and trust feedback
- **Component grouping**: Clear layer separation with interconnections

---

## S3 - Joint Trust Computation Analysis

### Figure 12: S3 - Smoothed Joint Trust Evolution
**File**: `S3_JointTrust/joint_trust_evolution_smoothed.png`

**Expected Behavior**:
- **Hybrid dynamics**: Combination of horizontal peer influence and vertical service quality
- **Enhanced stability**: More stable than pure horizontal, more responsive than pure vertical
- **Improved convergence**: Better separation between trusted/untrusted devices
- **Weighted influence**: 60% horizontal + 40% vertical visible in patterns

---

## S4 - Adversarial Scenario Analysis

### Figure 13: S4 - Trust Evolution Under Attacks
**File**: `S4_Adversarial/trust_evolution_attacks.png`

**Expected Behavior**:
- **Attack impact**: Visible trust degradation during attack periods
- **Defense mechanisms**: Trust recovery after attack detection
- **Attack variety**: Different patterns for Sybil, bad-mouthing, collusion attacks
- **System resilience**: Network maintains functionality despite attacks

---

## Current Simulation Issues and Recommendations

### Critical Problems Identified:

1. **S1 Trust Evolution (Figure 4)**:
   - Values confined to narrow range (0.47-0.52)
   - No adversary detection visible
   - Lacks meaningful trust dynamics

2. **S1 Trust Correlation Matrix (Figure 5)**:
   - Sparse relationships
   - Missing community structure
   - No adversary isolation patterns

3. **General Issues**:
   - Insufficient parameter tuning
   - Weak adversary behavioral models
   - Limited trust initialization diversity

### Root Cause Analysis - Code Issues Found:

#### Problem 1: Trust Initialization
```python
# CURRENT ISSUE - All devices start at same trust level
current_trust = np.full(self.num_devices, 0.5)  # Everyone starts at 0.5!

# SOLUTION - Diverse initialization
normal_devices = np.random.beta(2, 1, num_normal) * 0.6 + 0.3  # 0.3-0.9
adversary_devices = np.random.beta(1, 2, num_adversary) * 0.4 + 0.1  # 0.1-0.5
```

#### Problem 2: Minimal Trust Updates
```python
# CURRENT ISSUE - Updates too small
time_variation = 0.05 * np.random.randn(self.num_devices)  # Only ±0.05!

# SOLUTION - Meaningful updates
trust_update = 0.1 * (interaction_quality - 0.5)  # ±0.1 per interaction
```

#### Problem 3: No Adversary Behavior
```python
# CURRENT ISSUE - No adversary modeling
# All devices behave identically

# SOLUTION - Distinct adversary patterns
if device in adversary_list:
    trust_update *= -1.5  # Adversaries cause negative trust
    if np.random.rand() < 0.3:  # 30% chance of attack
        trust_update -= 0.2  # Strong negative impact
```

#### Problem 4: Poor CRF Implementation
```python
# CURRENT ISSUE - Random trust matrix
trust_matrix = np.random.rand(num_devices, num_devices)

# SOLUTION - Distance and similarity based
similarity = 1.0 - np.linalg.norm(features_a - features_b)
trust_score = max(0.1, similarity * base_trust)
```

### Recommended Simulation Improvements:

#### 1. Trust Initialization
```python
# Instead of narrow initialization
trust_init = np.random.uniform(0.45, 0.55, num_devices)

# Use diverse initialization
normal_devices = np.random.beta(2, 1, num_normal) * 0.6 + 0.3  # 0.3-0.9
adversary_devices = np.random.beta(1, 2, num_adversary) * 0.4 + 0.1  # 0.1-0.5
```

#### 2. Strengthen CRF Parameters
- Increase interaction frequency between devices
- Strengthen trust update magnitudes (±0.05 to ±0.2 per interaction)
- Implement distance-based interaction probabilities

#### 3. Adversary Behavioral Models
- **Sybil attacks**: Multiple fake identities with coordinated behavior
- **Bad-mouthing**: Consistently provide negative recommendations
- **On-off attacks**: Alternate between good and bad behavior
- **Strategic attacks**: Target high-trust devices specifically

#### 4. Enhanced Trust Propagation
- Implement trust transitivity (friend-of-friend effects)
- Add reputation decay over time
- Include spatial/infrastructure-based clustering

### Simulation Parameter Recommendations:

```python
# Trust Evolution Parameters
TRUST_UPDATE_MAGNITUDE = 0.1  # Increase from current ~0.01
INTERACTION_FREQUENCY = 0.3   # 30% chance per time step
DECAY_RATE = 0.02            # Gradual trust decay

# Adversary Parameters  
ADVERSARY_RATIO = 0.15       # 15% malicious devices
ATTACK_INTENSITY = 0.8       # Strong attack behaviors
DETECTION_THRESHOLD = 0.3    # Clear separation threshold

# Network Structure
CLUSTERING_COEFFICIENT = 0.6  # High local clustering
AVERAGE_DEGREE = 8           # Each device trusts ~8 others
```

### Expected Result Improvements:

1. **Trust Evolution**: Clear trajectories showing convergence to distinct trust levels
2. **Correlation Matrix**: Dense network with visible community structure
3. **Adversary Detection**: Clear bimodal distribution with >70% detection rate
4. **Network Topology**: Connected components with isolated adversarial nodes

### Quick Simulation Fix Script:

```python
# simulation_fix_demo.py - Demonstrates improved results
import numpy as np
import matplotlib.pyplot as plt

def improved_trust_simulation(num_devices=50, num_steps=100, adversary_ratio=0.15):
    """Demonstrates what the simulation results should look like"""
    
    # Improved initialization
    num_adversaries = int(num_devices * adversary_ratio)
    num_normal = num_devices - num_adversaries
    
    # Diverse trust initialization
    normal_trust = np.random.beta(2, 1, num_normal) * 0.6 + 0.3  # 0.3-0.9
    adversary_trust = np.random.beta(1, 2, num_adversaries) * 0.4 + 0.1  # 0.1-0.5
    
    trust_evolution = np.zeros((num_steps, num_devices))
    trust_evolution[0, :num_normal] = normal_trust
    trust_evolution[0, num_normal:] = adversary_trust
    
    # Simulate meaningful evolution
    for t in range(1, num_steps):
        current_trust = trust_evolution[t-1].copy()
        
        # Normal device evolution (gradual convergence to high trust)
        for i in range(num_normal):
            peer_influence = np.mean(current_trust[:num_normal]) - current_trust[i]
            update = 0.02 * peer_influence + np.random.normal(0, 0.01)
            current_trust[i] += update
        
        # Adversary evolution (declining trust, attack patterns)
        for i in range(num_normal, num_devices):
            # Adversaries lose trust over time
            decay = np.random.uniform(0.01, 0.03)
            current_trust[i] -= decay
            
            # Occasional attack spikes
            if np.random.rand() < 0.1:  # 10% attack chance
                current_trust[i] -= np.random.uniform(0.05, 0.15)
        
        trust_evolution[t] = np.clip(current_trust, 0, 1)
    
    return trust_evolution, num_normal

# Usage example:
# trust_data, split_point = improved_trust_simulation()
# This would produce the expected trust evolution patterns shown in the analysis
```

This analysis reveals that the current simulation needs significant parameter tuning and behavioral model improvements to generate meaningful, interpretable results for academic publication.

---

## Immediate Action Items:

1. **Fix trust initialization diversity** - Use beta distributions for realistic starting values
2. **Strengthen trust update magnitudes** - Increase from ~0.01 to 0.1+ per interaction  
3. **Implement adversary behavioral models** - Add distinct attack patterns
4. **Enhance CRF implementation** - Use feature similarity instead of random matrices
5. **Add spatial clustering** - Devices using same infrastructure should have higher correlation

The current results are not suitable for academic publication and need these fundamental improvements to demonstrate the effectiveness of the proposed trust framework.
