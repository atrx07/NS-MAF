import gym
import numpy as np

class DeterministicValidatorWrapper(gym.ActionWrapper):
    """
    Independent Symbolic Action Validator.
    Wraps the RL environment. When the agent outputs a categorical action distribution (or argmax),
    this wrapper intercepts it, applies the constraint mask, and ensures the action is valid.
    If an invalid action is proposed, it falls back to a safe action (e.g., Sleep/Analyse).
    """
    def __init__(self, env, constraint_generator, safe_fallback_action=0):
        super().__init__(env)
        self.constraint_generator = constraint_generator
        self.safe_fallback_action = safe_fallback_action # 0 is typically 'Sleep' in CybORG
        self._current_mask = None
        
    def step(self, action):
        # Validate action against the current mask
        if self._current_mask is not None and self._current_mask[action] == 0:
            # Action violates LLM-generated constraints!
            # Intercept and replace with safe fallback
            action = self.safe_fallback_action
            
        obs, reward, done, info = self.env.step(action)
        
        # Generate next mask for the new state
        self._current_mask = self.constraint_generator.generate_mask(obs, info)
        # Store mask in info for the policy to access during training
        info['action_mask'] = self._current_mask
        
        return obs, reward, done, info

    def reset(self, **kwargs):
        obs = self.env.reset(**kwargs)
        # Handle shimmy returning (obs, info)
        if isinstance(obs, tuple):
            obs_data, info = obs
            self._current_mask = self.constraint_generator.generate_mask(obs_data, info)
            info['action_mask'] = self._current_mask
            return obs_data, info
        else:
            self._current_mask = self.constraint_generator.generate_mask(obs)
            return obs
