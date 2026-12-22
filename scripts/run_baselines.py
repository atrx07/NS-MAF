import sys
import os
import numpy as np

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from environments.cyborg_env import make_cyborg_env

def run_random_baseline(episodes=5, max_steps=50):
    print("Initializing Gym-wrapped CybORG environment...")
    env = make_cyborg_env("Scenario2", "Blue")
    
    print(f"Observation Space: {env.observation_space}")
    print(f"Action Space: {env.action_space}")
    
    total_rewards = []
    
    for ep in range(episodes):
        obs = env.reset()
        ep_reward = 0
        
        for step in range(max_steps):
            # Sample random action from the wrapped action space
            action = env.action_space.sample()
            
            # Step the environment
            obs, reward, done, info = env.step(action)
            ep_reward += reward
            
            if done:
                break
                
        total_rewards.append(ep_reward)
        print(f"Episode {ep+1} | Total Reward: {ep_reward:.2f} | Steps: {step+1}")
        
    print(f"\n[B0] Random Baseline completed. Mean Reward: {np.mean(total_rewards):.2f} +/- {np.std(total_rewards):.2f}")

if __name__ == "__main__":
    run_random_baseline()