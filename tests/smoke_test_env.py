import sys
import os

try:
    from CybORG import CybORG
    import CybORG.Simulator.Scenarios.scenario_files as scenario_files
    from CybORG.Simulator.Scenarios.FileReaderScenarioGenerator import FileReaderScenarioGenerator
    print("[SUCCESS] CybORG imported successfully.")
except Exception as e:
    print(f"[ERROR] Failed to import CybORG: {e}")
    sys.exit(1)

def run_smoke_test():
    print("Initializing CybORG environment...")
    try:
        # Load Scenario2 via Generator
        path = os.path.join(os.path.dirname(scenario_files.__file__), "Scenario2.yaml")
        sg = FileReaderScenarioGenerator(path)
        cyborg = CybORG(scenario_generator=sg, environment='sim')
        
        # Reset the environment
        results = cyborg.reset(agent='Blue')
        obs = results.observation
        print("[SUCCESS] Environment reset.")
        print(f"Observation keys: {list(obs.keys())[:5]} ... (truncated)")
        
        # Execute random actions (B0 Baseline) for a few steps
        print("Running Random Agent (B0) for 5 steps...")
        action_space = cyborg.get_action_space('Blue')
        print(f"Action Space Size: {len(action_space)}")
        
        for i in range(5):
            # Select an action. In CybORG dict spaces, it's often a dict, but get_action_space returns a list of actions or dict.
            # CybORG standard API:
            action = cyborg.get_action_space('Blue')[0] if isinstance(cyborg.get_action_space('Blue'), list) else list(cyborg.get_action_space('Blue').keys())[0]
            
            # Step the environment
            results = cyborg.step(agent='Blue', action=action)
            print(f"Step {i+1} | Reward: {results.reward:.2f} | Action taken: {action.__class__.__name__}")
            
        print("[SUCCESS] Smoke test completed successfully.")

    except Exception as e:
        print(f"[ERROR] During smoke test execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_smoke_test()