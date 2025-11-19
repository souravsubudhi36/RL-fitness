import gymnasium as gym
from gymnasium import spaces
import numpy as np
from .simulated_user import SimulatedUser, Goal

class FitnessEnv(gym.Env):
    metadata = {"render_modes": ["human"]}

    def __init__(self):
        super().__init__()
        self.user = SimulatedUser()
        
        # Actions: 0: High Intensity, 1: Moderate, 2: Light, 3: Rest, 4: Diet
        self.action_space = spaces.Discrete(5)
        
        # Observation: [weight, fatigue, motivation, muscle_mass, cardio_level, current_goal_idx]
        # We normalize roughly: weight (0-200), fatigue (0-100), motivation (0-100), muscle (0-100), cardio (0-100), goal (0-3)
        self.observation_space = spaces.Box(
            low=np.array([0, 0, 0, 0, 0, 0]),
            high=np.array([200, 100, 100, 100, 100, 3]),
            dtype=np.float32
        )
        
        self.current_goal = Goal.WEIGHT_LOSS
        self.day = 0
        self.max_days = 30 # Episode length

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.user = SimulatedUser()
        self.day = 0
        self.current_goal = Goal.WEIGHT_LOSS # Start with weight loss
        
        return self._get_obs(), {}

    def step(self, action):
        prev_state = {
            "weight": self.user.weight,
            "muscle": self.user.muscle_mass,
            "cardio": self.user.cardio_level
        }
        
        user_stats = self.user.update(action, self.current_goal)
        self.day += 1
        
        # Dynamic Goal Switching (Simulated)
        # Every 10 days, maybe change goal
        if self.day % 10 == 0:
            self._switch_goal()
            
        reward = self._calculate_reward(prev_state, user_stats, action)
        terminated = self.day >= self.max_days
        truncated = False
        
        return self._get_obs(), reward, terminated, truncated, {"day": self.day, "goal": self.current_goal.name}

    def _get_obs(self):
        return np.array([
            self.user.weight,
            self.user.fatigue,
            self.user.motivation,
            self.user.muscle_mass,
            self.user.cardio_level,
            self.current_goal.value
        ], dtype=np.float32)

    def _switch_goal(self):
        # Simple logic: if weight is low, switch to muscle gain. If fatigue high, maintenance.
        if self.user.weight < 75 and self.current_goal == Goal.WEIGHT_LOSS:
            self.current_goal = Goal.MUSCLE_GAIN
        elif self.user.fatigue > 70:
            self.current_goal = Goal.MAINTENANCE
        else:
            # Randomly pick a new goal sometimes
            if np.random.random() < 0.3:
                self.current_goal = np.random.choice(list(Goal))

    def _calculate_reward(self, prev, curr, action):
        reward = 0.0
        
        # 1. Goal Progress
        if self.current_goal == Goal.WEIGHT_LOSS:
            reward += (prev["weight"] - curr["weight"]) * 10.0 # Positive if weight lost
        elif self.current_goal == Goal.MUSCLE_GAIN:
            reward += (curr["muscle_mass"] - prev["muscle"]) * 10.0
        elif self.current_goal == Goal.ENDURANCE:
            reward += (curr["cardio_level"] - prev["cardio"]) * 1.0
            
        # 2. Health Penalties/Bonuses
        if curr["fatigue"] > 80:
            reward -= 5.0 # Danger zone
        if curr["motivation"] < 20:
            reward -= 2.0 # Risk of quitting
            
        # 3. Consistency Bonus (simplified)
        if curr["motivation"] > 80:
            reward += 1.0
            
        return reward

    def render(self):
        print(f"Day {self.day} | Goal: {self.current_goal.name}")
        print(f"Stats: W={self.user.weight:.1f}kg, F={self.user.fatigue:.1f}, M={self.user.motivation:.1f}")
