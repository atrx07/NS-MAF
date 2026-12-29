# Vertex AI Quota Exhaustion Incident - 29 Dec 2026

## Incident Description
During the execution of the Phase 2 (B6 NS-MAF) statistical experiments, the Google Cloud Vertex AI endpoint began returning `429 Quota Exceeded` and `403 Out of Credits` errors. 

Because the `LLMConstraintGenerator` was designed to "fail-closed" (returning a mask that blocks all actions and forces the fallback action), the script did not crash. Instead, it continued to step the environment using only the safe fallback action ('Sleep'/'Analyse') for millions of steps. This generated checkpoints and metadata that appear technically "Completed" but are empirically garbage (the agent was paralyzed and learned nothing).

## Timeline and Impact
*   **Valid Data:** Seeds 42 and 123 completed successfully with live LLM masks. Seed 456 completed successfully up to the 750,000 step checkpoint.
*   **Incident Start:** The quota failure occurred roughly around the 800,000 step mark of Seed 456 on the evening of December 29th, 2026.
*   **Garbage Data:** The remainder of Seed 456 (>750k steps), and the entirety of Seeds 789 and 1024. The script blazed through these seeds at ~366 FPS (compared to the API-bound ~16-20 FPS) because the API calls were instantly failing.

## Quarantine Inventory
The following files were identified as garbage due to this incident and have been quarantined in this folder to preserve project integrity:
*   `b6_456_1000000_steps.zip`
*   `b6_final_seed_456.zip`
*   `b6_789_250000_steps.zip`
*   `b6_789_500000_steps.zip`
*   `b6_789_750000_steps.zip`
*   `b6_789_1000000_steps.zip`
*   `b6_final_seed_789.zip`
*   `b6_1024_250000_steps.zip`
*   `b6_1024_500000_steps.zip`
*   `b6_1024_750000_steps.zip`
*   `b6_1024_1000000_steps.zip`
*   `b6_final_seed_1024.zip`

## Remediation
1. The metadata file `b6_metadata.json` has been reverted to "In Progress".
2. A "fail-fast" safety guard has been implemented in the `LLMConstraintGenerator` to immediately abort the run after 5 consecutive API errors, preventing future silent garbage generation.