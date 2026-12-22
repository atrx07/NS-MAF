import os
import sys

# Add src to path before imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.evaluation import evaluate_policy
from environments.cyborg_env import make_cyborg_env

def train_baseline_ppo(total_timesteps=10000, save_path="results/processed/b2_ppo_model"):
    """
    Trains a standard, unconstrained PPO agent (Baseline B2) on the CybORG environment.
    """
    print(f"Initializing B2: Standard PPO Training for {total_timesteps} timesteps...")
    
    # Create the environment
    # Note: make_vec_env requires a callable that returns the env
    env = make_vec_env(lambda: make_cyborg_env(scenario_name="Scenario2", agent_name="Blue"), n_envs=1)
    
    # Initialize PPO Model
    model = PPO("MlpPolicy", env, verbose=1, learning_rate=3e-4, n_steps=2048, batch_size=64)
    
    # Train
    model.learn(total_timesteps=total_timesteps)
    
    # Save the model
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    model.save(save_path)
    print(f"Model saved to {save_path}")
    
    # Evaluate
    print("Evaluating trained B2 policy...")
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10)
    print(f"[B2] Standard PPO completed. Mean Reward: {mean_reward:.2f} +/- {std_reward:.2f}")
    
    return model, mean_reward

if __name__ == "__main__":
    train_baseline_ppo(total_timesteps=10000)