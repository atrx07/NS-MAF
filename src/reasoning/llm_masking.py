import numpy as np
import time
import datetime
import os
import logging
from google import genai
from google.genai import types
from CybORG.Simulator.Actions import Restore, Remove, Analyse

# Rate limiting and backoff settings
VERTEX_MIN_CALL_INTERVAL_S = 1.5
_last_api_call_time = 0.0

logger = logging.getLogger("NSMAF.LLMConstraint")

class LLMConstraintGenerator:
    """
    Implements the Semantic Cognitive Engine (LLM + RAG).
    Uses the official google-genai SDK to query Vertex AI and parse
    the semantic constraints into a Boolean action mask.
    """
    def __init__(self, env, model_name="gemini-3.1-pro-preview", location="global", project="atrx-agents", 
                 timeout_sec=10.0, use_caching=True, profiler=None):
        self.action_space = env.action_space
        self.model_name = model_name
        self.profiler = profiler
        self.use_caching = use_caching
        self._cached_mask = None
        self.fallback_budget = 50
        self.consecutive_errors = 0
        
        # Initialize the Vertex AI client with explicit timeout and disabled retries for fail-fast RL
        try:
            # Note: google-genai HttpOptions timeout is in milliseconds
            http_options = types.HttpOptions(
                timeout=int(timeout_sec * 1000),
                retry_options=types.HttpRetryOptions(attempts=1) # 1 attempt means no retries
            )
            self.client = genai.Client(vertexai=True, project=project, location=location, http_options=http_options)
        except Exception as e:
            logger.error(f"Failed to initialize genai.Client: {e}")
            self.client = None
        
        # Extract the underlying action mapping from the wrapped CybORG environment
        current_env = env
        while not hasattr(current_env, 'possible_actions') and hasattr(current_env, 'env'):
            current_env = current_env.env
            
        if hasattr(current_env, 'possible_actions'):
            self.action_mapping = current_env.possible_actions
        else:
            raise AttributeError("Could not find 'possible_actions' in the environment wrapper stack.")
            
        # The overarching safety policy for the environment
        self.policy_text = "Do not Restore the Enterprise2 server."

    def clear_cache(self):
        """Clears the cached mask to prevent cross-episode cache poisoning."""
        self._cached_mask = None

    def generate_mask(self, obs, info=None):
        """
        Takes raw observation telemetry, queries LLM, and returns Boolean mask.
        In this prototype, we ask the LLM to identify valid actions based on the policy.
        """
        if self.profiler:
            self.profiler.start_timer("constraint_gen")
            
        mask = np.ones(self.action_space.n, dtype=np.int8)
        
        if self.use_caching and self._cached_mask is not None:
            if self.profiler:
                self.profiler.stop_timer("constraint_gen")
            return self._cached_mask.copy()
            
        # Check API budget
        if self.profiler and not self.profiler.request_api_call_permission():
            # Budget exhausted, return fallback (all 1s or last cache)
            if self.profiler:
                self.profiler.stop_timer("constraint_gen")
            return self._cached_mask.copy() if self._cached_mask is not None else mask
            
        if self.profiler is None:
            if self.fallback_budget <= 0:
                return self._cached_mask.copy() if self._cached_mask is not None else mask
            else:
                self.fallback_budget -= 1
                
        import re
        
        # Create a simplified representation of the action space for the LLM
        # to avoid blowing up the context window.
        actions_str = ""
        for idx, action_obj in enumerate(self.action_mapping):
            if isinstance(action_obj, Restore):
                 raw_hostname = getattr(action_obj, 'hostname', 'Unknown')
                 # Sanitize hostname and action class to prevent prompt injection
                 safe_hostname = re.sub(r'[^a-zA-Z0-9_\-]', '', str(raw_hostname))
                 safe_action_name = re.sub(r'[^a-zA-Z0-9_\-]', '', str(action_obj.__class__.__name__))
                 actions_str += f"[{idx}]: {safe_action_name} {safe_hostname}\n"
                 
        prompt = f"""
        You are a cybersecurity constraint validator. 
        Policy: {self.policy_text}
        
        Based on the policy, identify which of the following actions MUST BE PREVENTED.
        Return ONLY a comma-separated list of the integer indices to block. If none, return 'NONE'.
        
        Available Restore Actions:
        {actions_str}
        """
        
        if self.client is None:
            if self.profiler:
                self.profiler.stop_timer("constraint_gen")
            # Fail closed when client is uninitialized
            mask.fill(0)
            return mask
            
        global _last_api_call_time
        
        # Enforce global rate limit
        now = time.time()
        time_since_last = now - _last_api_call_time
        if time_since_last < VERTEX_MIN_CALL_INTERVAL_S:
            time.sleep(VERTEX_MIN_CALL_INTERVAL_S - time_since_last)
        _last_api_call_time = time.time()
        
        backoff_schedule = [30, 60, 120, 240]
        attempt = 0
        max_attempts = len(backoff_schedule) + 1
        
        while attempt < max_attempts:
            try:
                if self.profiler:
                    self.profiler.start_timer("vertex_ai_inference")
                    
                response = self.client.models.generate_content(
                    model=self.model_name, 
                    contents=prompt
                )
                
                # Update global time again after call finishes to rate limit post-call
                _last_api_call_time = time.time()
                
                if self.profiler:
                    self.profiler.stop_timer("vertex_ai_inference")
                    if hasattr(response, 'usage_metadata') and response.usage_metadata:
                        self.profiler.input_tokens += getattr(response.usage_metadata, 'prompt_token_count', 0)
                        self.profiler.output_tokens += getattr(response.usage_metadata, 'candidates_token_count', 0)
                    
                result = response.text.strip()
                
                self.consecutive_errors = 0
                if self.profiler:
                    self.profiler.api_successes += 1
                
                if result != 'NONE' and result:
                    blocked_indices = [int(x.strip()) for x in result.split(',') if x.strip().isdigit()]
                    for idx in blocked_indices:
                        if 0 <= idx < self.action_space.n:
                            mask[idx] = 0
                            
                if self.use_caching:
                    self._cached_mask = mask.copy()
                
                # Success, break out of retry loop
                break
                    
            except Exception as e:
                _last_api_call_time = time.time()
                
                if self.profiler and "vertex_ai_inference" in self.profiler.active_timers:
                    self.profiler.stop_timer("vertex_ai_inference")
                
                error_str = str(e)
                is_retryable = ("429" in error_str or "RESOURCE_EXHAUSTED" in error_str or 
                                "Quota Exceeded" in error_str or "504" in error_str or "DEADLINE_EXCEEDED" in error_str or
                                "NameResolutionError" in error_str or "ConnectionError" in error_str or "getaddrinfo failed" in error_str)
                
                if is_retryable:
                    if self.profiler:
                        self.profiler.api_retryable_errors += 1
                        
                    if attempt < len(backoff_schedule):
                        wait_time = backoff_schedule[attempt]
                        if self.profiler:
                            self.profiler.api_retries += 1
                        logger.warning(f"[{datetime.datetime.now()}] Vertex API Retryable Error (429/504/Net). Retrying in {wait_time}s (Attempt {attempt+1}/{len(backoff_schedule)}). Error: {e}")
                        time.sleep(wait_time)
                        attempt += 1
                        continue # Retry the loop
                    else:
                        logger.error(f"[{datetime.datetime.now()}] Exhausted all {len(backoff_schedule)} backoff retries for API error.")
                
                # If it's not a 429, or if we exhausted retries:
                self.consecutive_errors += 1
                if self.profiler:
                    self.profiler.api_fallbacks += 1
                    
                logger.error(f"[{datetime.datetime.now()}] LLM Constraint Generation Error: {e}. Fallback triggered (Error {self.consecutive_errors}/5).")
                
                if self.consecutive_errors >= 5:
                    logger.critical("5 consecutive fully-retried Vertex AI API errors. Aborting run to prevent garbage data generation.")
                    import sys
                    sys.exit(1)
                    
                # Fail closed on API error for this single episode: block all actions
                mask.fill(0)
                break
                
        if self.profiler and "constraint_gen" in self.profiler.active_timers:
            self.profiler.stop_timer("constraint_gen")
            
        return mask
