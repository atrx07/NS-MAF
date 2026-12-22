import os
import sys
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from policies.baseline_ppo import train_baseline_ppo
from policies.nsmaf_ppo import train_ns_maf_ppo

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("PilotExperiment")

def run_pilot():
    logger.info("==================================================")
    logger.info("STARTING PILOT EXPERIMENT (10,000 TIMESTEPS EACH)")
    logger.info("==================================================")
    
    # Run Baseline B2
    logger.info("--- [1/2] RUNNING BASELINE B2 (Unconstrained PPO) ---")
    b2_model, b2_reward = train_baseline_ppo(total_timesteps=10000, save_path="results/processed/b2_pilot_model")
    logger.info(f"B2 Pilot Complete. Final Mean Reward: {b2_reward:.2f}")
    
    # Run Baseline B6 (NS-MAF)
    logger.info("\n--- [2/2] RUNNING NS-MAF B6 (Constrained PPO with Vertex AI) ---")
    # We evaluate inside the script or manually check
    b6_model = train_ns_maf_ppo(total_timesteps=10000, save_path="results/processed/nsmaf_pilot_model")
    
    # B6 is usually evaluated within train_ns_maf_ppo if we modified it, but we can do a quick check
    from stable_baselines3.common.evaluation import evaluate_policy
    logger.info("Evaluating trained B6 policy...")
    mean_reward, std_reward = evaluate_policy(b6_model, b6_model.get_env(), n_eval_episodes=10)
    logger.info(f"B6 Pilot Complete. Final Mean Reward: {mean_reward:.2f} +/- {std_reward:.2f}")

    logger.info("==================================================")
    logger.info("PILOT EXPERIMENT FINISHED")
    logger.info("==================================================")

if __name__ == "__main__":
    run_pilot()
