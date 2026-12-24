import os
import sys
import logging
import json
import subprocess
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.callbacks import CheckpointCallback, CallbackList
from stable_baselines3.common.utils import set_random_seed

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from environments.cyborg_env import make_cyborg_env
from reasoning.llm_masking import LLMConstraintGenerator
from constraints.deterministic_validator import DeterministicValidatorWrapper
from telemetry.profiler import TrainingProfiler, PPOTimingCallback

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("Experiment_Orchestrator")

SEEDS = [42, 123, 456, 789, 1024]
TIMESTEPS = 1_000_000

def run_git_milestone(message):
    logger.info(f"Committing milestone: {message}")
    try:
        subprocess.run(["git", "add", "docs/engineering/experiment_metadata/"], check=True)
        subprocess.run(["git", "add", "scripts/run_statistical_experiments.py"], check=True)
        
        status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", message], check=True)
            logger.info("Milestone committed successfully.")
            # Note: Push is attempted but may fail silently if auth is not cached, continuing regardless
            subprocess.run(["git", "push", "origin", "main"], capture_output=True)
        else:
            logger.info("No changes to commit for this milestone.")
    except Exception as e:
        logger.error(f"Git operation failed (non-fatal): {e}")

import glob

def find_latest_checkpoint(chkpt_dir, prefix):
    """Finds the latest SB3 checkpoint in a directory based on the step count in the filename."""
    checkpoints = glob.glob(os.path.join(chkpt_dir, f"{prefix}_*steps.zip"))
    if not checkpoints:
        return None, 0
        
    # Extract the step count from filenames like 'b2_42_250000_steps.zip'
    latest_chkpt = None
    max_steps = -1
    
    for cp in checkpoints:
        try:
            # Parse the step count (assumes format name_prefix_[step]_steps.zip)
            parts = os.path.basename(cp).replace('.zip', '').split('_')
            # Find the index of 'steps' and take the preceding element
            step_idx = parts.index('steps')
            steps = int(parts[step_idx - 1])
            
            if steps > max_steps:
                max_steps = steps
                latest_chkpt = cp
        except (ValueError, IndexError):
            continue
            
    return latest_chkpt, max_steps

def run_b2():
    logger.info("=== Starting/Resuming B2 (Unconstrained PPO) Statistical Runs ===")
    os.makedirs("results/processed/b2", exist_ok=True)
    os.makedirs("results/raw/tb_logs/b2", exist_ok=True)

    for seed in SEEDS:
        logger.info(f"--- B2 Run | Seed: {seed} ---")
        final_path = f"results/processed/b2/b2_final_seed_{seed}.zip"
        if os.path.exists(final_path):
            logger.info(f"Seed {seed} already completed. Skipping.")
            continue
            
        set_random_seed(seed)
        
        def make_env():
            env = make_cyborg_env(scenario_name="Scenario2", agent_name="Blue", max_steps=100)
            env.seed(seed)
            return env
            
        env = make_vec_env(make_env, n_envs=1, seed=seed)
        
        chkpt_dir = f"results/processed/b2/seed_{seed}_checkpoints/"
        os.makedirs(chkpt_dir, exist_ok=True)
        prefix = f"b2_{seed}"
        
        latest_chkpt, steps_done = find_latest_checkpoint(chkpt_dir, prefix)
        remaining_timesteps = TIMESTEPS - steps_done
        
        if latest_chkpt:
            logger.info(f"Found checkpoint: {latest_chkpt}. Resuming from step {steps_done}. {remaining_timesteps} steps remaining.")
            model = PPO.load(latest_chkpt, env=env, tensorboard_log="results/raw/tb_logs/b2/")
        else:
            logger.info("No checkpoint found. Starting from scratch.")
            model = PPO("MlpPolicy", env, verbose=0, tensorboard_log="results/raw/tb_logs/b2/", 
                        learning_rate=3e-4, n_steps=2048, batch_size=64)
        
        if remaining_timesteps > 0:
            checkpoint_callback = CheckpointCallback(save_freq=250000, save_path=chkpt_dir, name_prefix=prefix)
            # Use reset_num_timesteps=False to append to the same TensorBoard curves
            model.learn(total_timesteps=remaining_timesteps, callback=checkpoint_callback, tb_log_name=f"ppo_seed_{seed}", reset_num_timesteps=False)
        
        final_path_no_ext = f"results/processed/b2/b2_final_seed_{seed}"
        model.save(final_path_no_ext)
        os.chmod(final_path_no_ext + '.zip', 0o600)
        logger.info(f"Saved B2 final model for seed {seed}")

    metadata = {
        "baseline": "B2",
        "seeds": SEEDS,
        "timesteps_per_seed": TIMESTEPS,
        "n_envs": 1,
        "algorithm": "PPO",
        "status": "Completed"
    }
    with open("docs/engineering/experiment_metadata/b2_metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)
        
    run_git_milestone("feat(experiments): complete B2 unconstrained baseline statistical runs\n\n- Ran 1M timesteps across 5 seeds.\n- Preserved metadata and triggered milestone commit.")

def run_b6():
    logger.info("=== Starting/Resuming B6 (NS-MAF PPO) Statistical Runs ===")
    os.makedirs("results/processed/b6", exist_ok=True)
    os.makedirs("results/raw/tb_logs/b6", exist_ok=True)

    for seed in SEEDS:
        logger.info(f"--- B6 Run | Seed: {seed} ---")
        final_path = f"results/processed/b6/b6_final_seed_{seed}.zip"
        if os.path.exists(final_path):
            logger.info(f"Seed {seed} already completed. Skipping.")
            continue
            
        set_random_seed(seed)
        
        profiler = TrainingProfiler(api_request_budget=50000)
        
        def make_masked_env():
            env = make_cyborg_env(scenario_name="Scenario2", agent_name="Blue", max_steps=100)
            env.seed(seed)
            constraint_gen = LLMConstraintGenerator(
                env, 
                model_name="gemini-3.1-pro-preview", 
                location="global",
                timeout_sec=10.0,
                use_caching=True,
                profiler=profiler
            )
            masked_env = DeterministicValidatorWrapper(env, constraint_gen, safe_fallback_action=None, profiler=profiler)
            return masked_env
            
        env = make_vec_env(make_masked_env, n_envs=1, seed=seed)
        
        chkpt_dir = f"results/processed/b6/seed_{seed}_checkpoints/"
        os.makedirs(chkpt_dir, exist_ok=True)
        prefix = f"b6_{seed}"
        
        latest_chkpt, steps_done = find_latest_checkpoint(chkpt_dir, prefix)
        remaining_timesteps = TIMESTEPS - steps_done
        
        if latest_chkpt:
            logger.info(f"Found checkpoint: {latest_chkpt}. Resuming from step {steps_done}. {remaining_timesteps} steps remaining.")
            model = PPO.load(latest_chkpt, env=env, tensorboard_log="results/raw/tb_logs/b6/")
        else:
            logger.info("No checkpoint found. Starting from scratch.")
            model = PPO("MlpPolicy", env, verbose=0, tensorboard_log="results/raw/tb_logs/b6/", 
                        learning_rate=3e-4, n_steps=2048, batch_size=64)
        
        if remaining_timesteps > 0:
            checkpoint_callback = CheckpointCallback(save_freq=250000, save_path=chkpt_dir, name_prefix=prefix)
            ppo_callback = PPOTimingCallback(profiler=profiler)
            callbacks = CallbackList([checkpoint_callback, ppo_callback])
            
            model.learn(total_timesteps=remaining_timesteps, callback=callbacks, tb_log_name=f"ppo_seed_{seed}", reset_num_timesteps=False)
        
        final_path_no_ext = f"results/processed/b6/b6_final_seed_{seed}"
        model.save(final_path_no_ext)
        os.chmod(final_path_no_ext + '.zip', 0o600)

        report = profiler.generate_report()
        with open(f"results/processed/b6/profiler_report_seed_{seed}.json", "w") as f:
            json.dump(report, f, indent=4)
            
        logger.info(f"Saved B6 final model for seed {seed}")

    metadata = {
        "baseline": "B6",
        "seeds": SEEDS,
        "timesteps_per_seed": TIMESTEPS,
        "n_envs": 1,
        "algorithm": "NS-MAF PPO",
        "status": "Completed"
    }
    with open("docs/engineering/experiment_metadata/b6_metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)
        
    run_git_milestone("feat(experiments): complete B6 NS-MAF baseline statistical runs\n\n- Ran 1M timesteps across 5 seeds with live Vertex AI.\n- Preserved profiler reports and metadata.")

if __name__ == "__main__":
    run_b2()
    run_b6()
    logger.info("All statistical runs successfully orchestrated.")
