import os
import sys
import logging

# Ensure modules resolve correctly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from environments.cyborg_env import make_cyborg_env
from reasoning.llm_masking import LLMConstraintGenerator
from constraints.deterministic_validator import DeterministicValidatorWrapper
from telemetry.profiler import TrainingProfiler

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("ProfilerScript")

def run_profiling(steps=50, use_caching=False, budget=20):
    logger.info(f"=== Starting Profiling Run: steps={steps}, caching={use_caching}, budget={budget} ===")
    
    profiler = TrainingProfiler(api_request_budget=budget)
    
    # Init Env
    env = make_cyborg_env(scenario_name="Scenario2", agent_name="Blue")
    
    # Init LLM Generator with profiler
    constraint_gen = LLMConstraintGenerator(
        env, 
        model_name="gemini-3.1-pro-preview", 
        location="global",
        timeout_sec=5.0, # short timeout to avoid hanging
        use_caching=use_caching,
        profiler=profiler
    )
    
    # Wrap
    masked_env = DeterministicValidatorWrapper(env, constraint_gen, profiler=profiler)
    
    # Reset
    obs = masked_env.reset()
    
    # Step loop
    for i in range(steps):
        # Sample random action (this simulates an untrained policy output)
        action = masked_env.action_space.sample()
        
        # We also want to roughly mock PPO update time, but we don't have it natively here.
        # We can just measure the environment interaction part.
        
        obs, reward, done, info = masked_env.step(action)
        
        if done:
            obs = masked_env.reset()
            
    # Print report
    profiler.print_summary_table()
    return profiler

if __name__ == "__main__":
    logger.info("Running Baseline Profiling (LLM Every Step - No Cache)")
    run_profiling(steps=20, use_caching=False, budget=10)
    
    print("\n\n")
    logger.info("Running Optimized Profiling (LLM Cached)")
    run_profiling(steps=200, use_caching=True, budget=10)
