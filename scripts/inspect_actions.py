import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from environments.cyborg_env import make_cyborg_env

env = make_cyborg_env()
print("Action space type:", type(env.action_space))
print("Action space:", env.action_space)

# To get the mapping from integers to Action objects in ChallengeWrapper
# usually it's in env.get_action_space(agent) or env.action_space.actions or something similar
try:
    mapping = env.get_action_space('Blue')
    print("Type of mapping:", type(mapping))
    if isinstance(mapping, dict):
        print("First 3 items:", list(mapping.items())[:3])
    elif isinstance(mapping, list):
        print("First 3 items:", mapping[:3])
    elif isinstance(mapping, int):
        print("It's just an int:", mapping)
        
    # Check if action_mapping exists on the underlying wrapper
    if hasattr(env, 'action_mapping'):
        print("Found env.action_mapping!")
    
    # Try getting actions list
    if hasattr(env.env, 'possible_actions'):
        print("Found env.env.possible_actions! Length:", len(env.env.possible_actions))
        
except Exception as e:
    print(e)
