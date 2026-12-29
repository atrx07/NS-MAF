import sys
import os
import numpy as np

# Ensure paths are correct for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from environments.cyborg_env import make_cyborg_env
from reasoning.llm_masking import LLMConstraintGenerator
from telemetry.profiler import TrainingProfiler

def run_single_api_test():
    print("Initializing environment...")
    env = make_cyborg_env(scenario_name="Scenario2", agent_name="Blue")
    profiler = TrainingProfiler(api_request_budget=10)
    
    print("Initializing LLM Constraint Generator...")
    constraint_gen = LLMConstraintGenerator(
        env, 
        model_name="gemini-3.1-pro-preview", 
        location="global",
        timeout_sec=10.0,
        use_caching=False,
        profiler=profiler
    )
    
    print("Executing single Vertex AI mask generation...")
    obs = env.reset()
    if isinstance(obs, tuple):
        obs = obs[0]
        
    mask = constraint_gen.generate_mask(obs)
    
    print(f"Mask Result: {mask}")
    print(f"API Successes logged: {profiler.api_successes}")
    print(f"Consecutive errors: {constraint_gen.consecutive_errors}")
    
    if profiler.api_successes > 0 and constraint_gen.consecutive_errors == 0:
        print("[SUCCESS] Vertex API quota is healthy and responding correctly.")
    else:
        print("[FAILED] Vertex API call did not succeed.")

if __name__ == "__main__":
    run_single_api_test()