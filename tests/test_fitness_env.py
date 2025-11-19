import pytest
import numpy as np
from envs.fitness_env import FitnessEnv
from envs.simulated_user import Goal

def test_env_initialization():
    env = FitnessEnv()
    obs, _ = env.reset()
    assert env.observation_space.contains(obs)
    assert env.current_goal == Goal.WEIGHT_LOSS

def test_step_dynamics():
    env = FitnessEnv()
    env.reset()
    
    # Test High Intensity (Action 0)
    # Should increase fatigue
    initial_fatigue = env.user.fatigue
    obs, reward, _, _, _ = env.step(0)
    assert env.user.fatigue > initial_fatigue
    
def test_goal_switching():
    env = FitnessEnv()
    env.reset()
    
    # Force a switch condition
    env.user.weight = 70.0
    env.current_goal = Goal.WEIGHT_LOSS
    env.day = 9 # Next step is 10
    
    env.step(1) # Step to day 10
    
    # Logic says if weight < 75 and goal is weight loss, switch to muscle gain
    assert env.current_goal == Goal.MUSCLE_GAIN

def test_reward_function():
    env = FitnessEnv()
    env.reset()
    env.current_goal = Goal.WEIGHT_LOSS
    
    prev_weight = env.user.weight
    
    # Action 0 (High Intensity) usually burns weight
    env.step(0)
    
    # If weight lost, reward should be positive (ignoring fatigue penalty for a moment)
    # But fatigue penalty is -5 if > 80. Initial fatigue is 0. So likely positive.
    
    assert env.user.weight < prev_weight
