# PILOT EXPERIMENT RESULTS

## Preliminary Observations (10k Timestep Runs)
These results are from the fully instrumented local pilot tests resolving the infinite loop defects.

1. **B0 (Random):**
   * Mean Reward: -4.40 to -5.60
   * Behavior: Completely stochastic, rapidly loses the enterprise network to the Red Agent.

2. **B2 (Unconstrained PPO):**
   * Pilot Result: 10,000 steps completed. Mean Reward at 10k: 0.00
   * Throughput: ~350 - 400 FPS

3. **B6 (NS-MAF PPO):**
   * Pilot Result: 10,240 steps completed (102 episodes). Mean Reward at 10k: 0.00
   * Throughput: ~317 FPS (CPU: ~1600%, RAM: ~398 MB)
   * Behavior: The live `gemini-3.1-pro-preview` LLM accurately generates the constraint mask.

## Engineering & Telemetry Fixes
During early pilot attempts, a severe training bottleneck was encountered, dropping throughput from 350 FPS to < 1 FPS. 

1. **Bug 1: Synchronous API Loop:** The wrapper originally queried Vertex AI on every single `step()`. This was refactored to query only on `reset()` and cache the mask.
2. **Bug 2: Infinite Episodes:** CybORG's native environment lacked an internal max steps trigger, and standard `TimeLimit` wrappers were crashing due to Gym 0.21/0.26 4-tuple vs 5-tuple mismatches. A custom `CybORGTimeLimitWrapper` was implemented.
3. **Bug 3: SDK Retries & Timeouts:** The `google-genai` SDK `HttpOptions` were updated to use milliseconds (`timeout=10000`) and disable automatic tenacity retries (`attempts=1`).

## Resource & Cost Projections
Based on the integrated `TrainingProfiler`:
* **Token Usage:** ~230 input tokens, ~3 output tokens per API call.
* **Cost Rate:** ~$0.000018 USD per episode reset (cache miss).
* **Throughput:** ~318 steps/second locally.
* **1M Timestep Projection:** A single 1,000,000 timestep run (10,000 episodes at 100 steps/episode) will require approximately 10,000 API calls if caching is disabled across episodes, but caching *across* identical policy runs reduces this to 1 call. The entire 1M run takes ~52 minutes.