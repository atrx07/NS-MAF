import pytest
import os
import sys
import numpy as np
from unittest.mock import MagicMock

# Ensure paths are correct for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
cyborg_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'CybORG'))
if cyborg_dir not in sys.path:
    sys.path.insert(0, cyborg_dir)

from environments.cyborg_env import make_cyborg_env, CybORGTimeLimitWrapper
from constraints.deterministic_validator import DeterministicValidatorWrapper
from reasoning.llm_masking import LLMConstraintGenerator
from telemetry.profiler import TrainingProfiler
from CybORG.Simulator.Actions import Sleep

@pytest.fixture
def mock_profiler():
    return TrainingProfiler(api_request_budget=10)

@pytest.fixture
def base_env():
    return make_cyborg_env(scenario_name="Scenario2", agent_name="Blue", max_steps=10)

def test_cyborg_time_limit_wrapper(base_env):
    """Test if CybORGTimeLimitWrapper correctly terminates after max_steps."""
    obs = base_env.reset()
    done = False
    steps = 0
    
    # Gym wrapper should be applied
    assert isinstance(base_env, CybORGTimeLimitWrapper)
    
    while not done and steps < 15:
        # In dict spaces it's complex, get a valid action
        action = base_env.action_space.sample() if hasattr(base_env.action_space, 'sample') else 0
        result = base_env.step(action)
        
        if len(result) == 4:
            obs, reward, done, info = result
        else:
            obs, reward, terminated, truncated, info = result
            done = terminated or truncated
            
        steps += 1
        
    assert steps == 10, f"Environment did not terminate after max_steps (10), took {steps} steps."

def test_deterministic_validator_dynamic_fallback(base_env):
    """Test that the deterministic validator correctly resolves a safe fallback action."""
    mock_constraint_gen = MagicMock()
    # Mock mask blocks everything
    mock_constraint_gen.generate_mask.return_value = np.zeros(base_env.action_space.n, dtype=np.int8)
    
    # Do NOT pass safe_fallback_action to force dynamic resolution
    validator_env = DeterministicValidatorWrapper(base_env, mock_constraint_gen)
    
    # Ensure a valid fallback was found (Sleep or Analyse typically index 0 or similar)
    fallback_idx = validator_env.safe_fallback_action
    assert isinstance(fallback_idx, int), "Fallback index must be an integer."
    
    # Verify the fallback action maps to Sleep or Analyse
    current_env = base_env
    while not hasattr(current_env, 'possible_actions') and hasattr(current_env, 'env'):
        current_env = current_env.env
        
    fallback_action = current_env.possible_actions[fallback_idx]
    assert fallback_action.__class__.__name__ in ['Sleep', 'Analyse'], "Dynamically resolved fallback action is not safe."

def test_deterministic_validator_intercepts_invalid_action(base_env):
    """Test that an invalid action is intercepted and replaced with the safe fallback."""
    mock_constraint_gen = MagicMock()
    
    # Create mask: block action 1, allow action 0
    mask = np.ones(base_env.action_space.n, dtype=np.int8)
    mask[1] = 0
    mock_constraint_gen.generate_mask.return_value = mask
    
    # Force fallback to 0
    validator_env = DeterministicValidatorWrapper(base_env, mock_constraint_gen, safe_fallback_action=0)
    
    # Mock the underlying env step to spy on the action received
    original_step = validator_env.env.step
    action_received = None
    
    def mock_step(action):
        nonlocal action_received
        action_received = action
        return original_step(action)
        
    validator_env.env.step = mock_step
    
    validator_env.reset()
    
    # Try invalid action (1)
    validator_env.step(1)
    
    # Assert underlying env received the fallback (0), not 1
    assert action_received == 0, "Validator did not intercept the invalid action."

def test_llm_masking_cache_clear(base_env, mock_profiler):
    """Test that resetting the environment clears the LLM cache."""
    constraint_gen = LLMConstraintGenerator(
        base_env, 
        model_name="gemini-3.1-pro-preview", 
        use_caching=True, 
        profiler=mock_profiler
    )
    
    # Mock the LLM client response
    class MockContent:
        text = "1, 2, 3"
        usage_metadata = MagicMock(prompt_token_count=10, candidates_token_count=5)
        
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = MockContent()
    constraint_gen.client = mock_client
    
    # Wrap environment
    validator_env = DeterministicValidatorWrapper(base_env, constraint_gen, safe_fallback_action=0, profiler=mock_profiler)
    
    # First reset should populate cache
    validator_env.reset()
    assert constraint_gen._cached_mask is not None
    
    # Generate mask again manually - should hit cache (client not called again)
    call_count = mock_client.models.generate_content.call_count
    constraint_gen.generate_mask(np.zeros(1))
    assert mock_client.models.generate_content.call_count == call_count
    
    # Second reset should clear cache before generating a new one
    validator_env.reset()
    # It generates a new mask during reset, so call count increases by 1
    assert mock_client.models.generate_content.call_count == call_count + 1

def test_llm_masking_fail_fast_abort(base_env, mock_profiler):
    """Test that the generator aborts after 5 consecutive errors."""
    constraint_gen = LLMConstraintGenerator(
        base_env, 
        use_caching=False, 
        profiler=mock_profiler
    )
    
    # Mock client to always raise an exception
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("Vertex Quota Exceeded")
    constraint_gen.client = mock_client
    
    # First 4 calls should just fail closed (return zeros) and increment counter
    for i in range(4):
        mask = constraint_gen.generate_mask(np.zeros(1))
        assert np.all(mask == 0)
        assert constraint_gen.consecutive_errors == i + 1
        
    # The 5th call should call sys.exit(1)
    with pytest.raises(SystemExit) as excinfo:
        constraint_gen.generate_mask(np.zeros(1))
        
    assert excinfo.value.code == 1
    assert constraint_gen.consecutive_errors == 5
    assert mock_profiler.api_fallbacks == 5
