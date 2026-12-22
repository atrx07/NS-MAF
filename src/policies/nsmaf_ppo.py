import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from environments.cyborg_env import make_cyborg_env
from reasoning.llm_masking import LLMConstraintGenerator
from constraints.deterministic_validator import DeterministicValidatorWrapper

def train_ns_maf_ppo(total_timesteps=10000, save_path="results/processed/nsmaf_ppo_model"):
    """
    Trains the NS-MAF agent (Baseline B5/B6) on CybORG.
    This integrates the LLM Constraint Generator and Deterministic Validator.
    """
    print(f"Initializing NS-MAF PPO Training for {total_timesteps} timesteps...")
    
    def make_masked_env():
        env = make_cyborg_env(scenario_name="Scenario2", agent_name="Blue")
        constraint_gen = LLMConstraintGenerator(env)
        masked_env = DeterministicValidatorWrapper(env, constraint_gen, safe_fallback_action=0)
        return masked_env
        
    # Create the masked environment
    env = make_vec_env(make_masked_env, n_envs=1)
    
    # Initialize PPO Model
    # Note: In a true implementation, we'd use sb3-contrib's MaskablePPO to apply the mask 
    # natively to the probability distribution during training. 
    # Here, our Wrapper enforces it at the environment level as a fallback.
    model = PPO("MlpPolicy", env, verbose=1, learning_rate=3e-4, n_steps=2048, batch_size=64)
    
    # Train
    model.learn(total_timesteps=total_timesteps)
    
    # Save the model
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    model.save(save_path)
    print(f"Model saved to {save_path}")
    
    return model

if __name__ == "__main__":
    train_ns_maf_ppo(total_timesteps=10000)