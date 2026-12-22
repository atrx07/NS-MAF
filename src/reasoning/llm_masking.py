import numpy as np
from CybORG.Simulator.Actions import Restore, Remove, Analyse

class LLMConstraintGenerator:
    """
    Simulates the Semantic Cognitive Engine (LLM + RAG).
    For this prototype, it implements a structured interface and hardcodes a simulated 
    semantic translation of "Do not Restore Enterprise2".
    """
    def __init__(self, env):
        self.action_space = env.action_space
        
        # Extract the underlying action mapping from the wrapped CybORG environment
        # ChallengeWrapper -> OpenAIGymWrapper -> BaseWrapper -> possible_actions
        # (This varies by wrapper stack, so we traverse env.env until we find it)
        current_env = env
        while not hasattr(current_env, 'possible_actions') and hasattr(current_env, 'env'):
            current_env = current_env.env
            
        if hasattr(current_env, 'possible_actions'):
            self.action_mapping = current_env.possible_actions
        else:
            raise AttributeError("Could not find 'possible_actions' in the environment wrapper stack.")

    def generate_mask(self, obs, info=None):
        """
        Takes raw observation telemetry, queries LLM (simulated here), and returns Boolean mask.
        """
        mask = np.ones(self.action_space.n, dtype=np.int8)
        
        # Simulated LLM semantic rule: "Never Restore the Enterprise2 server"
        for action_idx, action_obj in enumerate(self.action_mapping):
            if isinstance(action_obj, Restore) and action_obj.hostname == "Enterprise2":
                mask[action_idx] = 0
                
        return mask
