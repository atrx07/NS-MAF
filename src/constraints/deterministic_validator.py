import gym
import numpy as np

class DeterministicValidatorWrapper(gym.ActionWrapper):
    """
    Independent Symbolic Action Validator.
    Wraps the RL environment. When the agent outputs a categorical action distribution (or argmax),
    this wrapper intercepts it, applies the constraint mask, and ensures the action is valid.
    If an invalid action is proposed, it falls back to a safe action (e.g., Sleep/Analyse).
    """
    def __init__(self, env, constraint_generator, safe_fallback_action=None, profiler=None):
        super().__init__(env)
        self.constraint_generator = constraint_generator
        self.profiler = profiler
        self._current_mask = None
        
        # Dynamically resolve safe fallback if not provided
        if safe_fallback_action is not None:
            self.safe_fallback_action = safe_fallback_action
        else:
            self.safe_fallback_action = self._resolve_safe_fallback()
            
    def _resolve_safe_fallback(self):
        """Dynamically finds a safe action index (Sleep or Analyse) from possible actions."""
        current_env = self.env
        while not hasattr(current_env, 'possible_actions') and hasattr(current_env, 'env'):
            current_env = current_env.env
            
        if hasattr(current_env, 'possible_actions'):
            for idx, action in enumerate(current_env.possible_actions):
                action_name = action.__class__.__name__
                if action_name in ['Sleep', 'Analyse']:
                    return idx
        
        # Fallback to 0 only if resolution completely fails
        return 0
        
    def step(self, action):
        # Validate action against the current mask
        if self._current_mask is not None and self._current_mask[action] == 0:
            # Action violates LLM-generated constraints!
            # Intercept and replace with safe fallback
            action = self.safe_fallback_action
            
        if self.profiler:
            self.profiler.start_timer("env_step")
            
        result = self.env.step(action)
        
        # Handle Gym 0.21 (4 tuple) vs Gym 0.26 (5 tuple)
        if len(result) == 4:
            obs, reward, done, info = result
            if self.profiler:
                self.profiler.stop_timer("env_step")
                self.profiler.step_count += 1
                if done:
                    self.profiler.episode_count += 1

            info['action_mask'] = self._current_mask
            if self.profiler:
                self.profiler.log_progress()
            return obs, reward, done, info
            
        elif len(result) == 5:
            obs, reward, terminated, truncated, info = result
            done = terminated or truncated
            if self.profiler:
                self.profiler.stop_timer("env_step")
                self.profiler.step_count += 1
                if done:
                    self.profiler.episode_count += 1

            info['action_mask'] = self._current_mask
            if self.profiler:
                self.profiler.log_progress()
            return obs, reward, terminated, truncated, info

    def reset(self, **kwargs):
        if self.profiler:
            self.profiler.start_timer("env_reset")
        obs = self.env.reset(**kwargs)
        if self.profiler:
            self.profiler.stop_timer("env_reset")
            # In RL, reset indicates the start of a new episode, but here we count
            # completed episodes at step(done). We don't double count.
            
        # Generate the constraint mask ONCE per episode during reset
        if hasattr(self.constraint_generator, 'clear_cache'):
            self.constraint_generator.clear_cache()
            
        # Handle shimmy returning (obs, info)
        if isinstance(obs, tuple):
            obs_data, info = obs
            self._current_mask = self.constraint_generator.generate_mask(obs_data, info)
            self._current_mask[self.safe_fallback_action] = 1
            info['action_mask'] = self._current_mask
            return obs_data, info
        else:
            self._current_mask = self.constraint_generator.generate_mask(obs)
            self._current_mask[self.safe_fallback_action] = 1
            return obs
