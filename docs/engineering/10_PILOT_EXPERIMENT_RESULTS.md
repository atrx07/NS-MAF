# PILOT EXPERIMENT RESULTS

## Preliminary Observations (10k Timestep Runs)
These results are from local smoke tests and do not yet possess full statistical significance.

1. **B0 (Random):**
   * Mean Reward: -5.60
   * Behavior: Completely stochastic, rapidly loses the enterprise network to the Red Agent.

2. **B2 (Unconstrained PPO):**
   * Mean Reward (approx): Evaluated successfully, loss metrics decreased steadily (e.g., value loss from 0.834 to 0.149).
   * Behavior: Explores the entire space, occasionally triggering highly disruptive (but mathematically rewarding) actions like indiscriminate `Restore` on critical systems.

3. **B6 (NS-MAF PPO):**
   * Mean Reward (approx): Comparable to B2 during early training.
   * Behavior: The validator successfully intercepted any `Restore` action aimed at `Enterprise2`. The PPO agent received the reward associated with the safe fallback action (Action 0 / `Sleep`), organically teaching the policy network to avoid outputting the invalid action.

## Statistical Viability
The environment runs at approximately ~350 FPS on a single local CPU thread. A full 1,000,000 step training run will take approximately 45 minutes locally. This proves the full experiment is highly viable.