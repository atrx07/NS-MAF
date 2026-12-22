import os
import gym
from CybORG import CybORG
from CybORG.Simulator.Scenarios.FileReaderScenarioGenerator import FileReaderScenarioGenerator
import CybORG.Simulator.Scenarios.scenario_files as scenario_files
from CybORG.Agents.Wrappers import ChallengeWrapper

def make_cyborg_env(scenario_name="Scenario2", agent_name='Blue'):
    """
    Creates a standard Gym-compatible CybORG environment.
    Uses ChallengeWrapper to flatten observation and action spaces for RL compatibility.
    """
    path = os.path.join(os.path.dirname(scenario_files.__file__), f"{scenario_name}.yaml")
    sg = FileReaderScenarioGenerator(path)
    cyborg = CybORG(scenario_generator=sg, environment='sim')
    
    # Standard CAGE Challenge wrapper stack for RL
    env = ChallengeWrapper(env=cyborg, agent_name=agent_name)
    
    # Patch seed method for Shimmy/SB3 compatibility
    def seed(seed=None):
        pass
    
    env.seed = seed
    
    return env
