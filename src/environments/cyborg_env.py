import os
import sys
import gym

# Ensure local CybORG package is properly positioned in sys.path
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from CybORG import CybORG
from CybORG.Simulator.Scenarios.FileReaderScenarioGenerator import FileReaderScenarioGenerator
import CybORG.Simulator.Scenarios.scenario_files as scenario_files
from CybORG.Agents.Wrappers import ChallengeWrapper

class CybORGTimeLimitWrapper(gym.Wrapper):
    """
    A custom TimeLimit wrapper designed specifically for CybORG's older Gym <=0.21
    action space that returns (obs, reward, done, info). It safely terminates 
    episodes after a maximum number of steps.
    """
    def __init__(self, env, max_steps=100):
        super().__init__(env)
        self.max_steps = max_steps
        self.current_step = 0
        
    def step(self, action):
        result = self.env.step(action)
        self.current_step += 1
        
        # Handle Gym 0.21 (4 tuple)
        if len(result) == 4:
            obs, reward, done, info = result
            if self.current_step >= self.max_steps:
                done = True
                info['TimeLimit.truncated'] = True
            return obs, reward, done, info
            
        # Handle Gym 0.26 (5 tuple) just in case
        elif len(result) == 5:
            obs, reward, terminated, truncated, info = result
            if self.current_step >= self.max_steps:
                truncated = True
            return obs, reward, terminated, truncated, info
            
        return result
        
    def reset(self, **kwargs):
        self.current_step = 0
        return self.env.reset(**kwargs)

def make_cyborg_env(scenario_name="Scenario2", agent_name='Blue', max_steps=100):
    """
    Creates a standard Gym-compatible CybORG environment.
    Uses ChallengeWrapper to flatten observation and action spaces for RL compatibility,
    and enforces a maximum episode length (typically 100 for Scenario2).
    """
    path = os.path.join(os.path.dirname(scenario_files.__file__), f"{scenario_name}.yaml")
    sg = FileReaderScenarioGenerator(path)
    cyborg = CybORG(scenario_generator=sg, environment='sim')
    
    # Standard CAGE Challenge wrapper stack for RL
    env = ChallengeWrapper(env=cyborg, agent_name=agent_name)
    
    # Enforce episode length using custom 0.21 compatible wrapper
    env = CybORGTimeLimitWrapper(env, max_steps=max_steps)
    
    # Patch seed method for Shimmy/SB3 compatibility
    def seed(seed=None):
        if seed is not None:
            cyborg.set_seed(seed)
            if hasattr(env, 'action_space'):
                env.action_space.seed(seed)
            if hasattr(env, 'observation_space'):
                env.observation_space.seed(seed)
        return [seed]

    env.seed = seed
    
    return env
