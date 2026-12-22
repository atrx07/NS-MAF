# BASELINE SPECIFICATION

1. **B0: Random Agent**
   * Selects uniformly from `env.action_space.sample()`.
   * Purpose: Verifies environment sanity and sets the absolute minimum reward baseline.

2. **B2: Unconstrained PPO**
   * Standard SB3 PPO interacting with the `ChallengeWrapper`.
   * Purpose: The primary comparative baseline. Shows the default exploration behavior of an RL agent trying to find optimal defensive moves without business constraints.

3. **B6: NS-MAF PPO (Current Prototype)**
   * SB3 PPO interacting with the `DeterministicValidatorWrapper`.
   * Purpose: Evaluates the performance of the agent when the LLM constraint ("Do not Restore Enterprise2") is actively enforced.