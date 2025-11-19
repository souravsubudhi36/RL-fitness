import numpy as np
from enum import Enum

class Goal(Enum):
    WEIGHT_LOSS = 0
    MUSCLE_GAIN = 1
    ENDURANCE = 2
    MAINTENANCE = 3

class SimulatedUser:
    def __init__(self):
        self.weight = 80.0  # kg
        self.fatigue = 0.0  # 0-100
        self.motivation = 80.0  # 0-100
        self.muscle_mass = 30.0 # kg (simplified)
        self.cardio_level = 50.0 # 0-100
        
    def update(self, action, current_goal):
        """
        Update user state based on action.
        Actions:
        0: High Intensity Workout (HIIT/Heavy Lifting)
        1: Moderate Workout (Jogging/Normal Weights)
        2: Light Recovery (Walking/Stretching)
        3: Rest Day
        4: Adjust Diet (Cut Calories)
        """
        
        # Base metabolic burn (simplified)
        weight_change = 0.0
        fatigue_change = -5.0 # Recovery by default
        motivation_change = 0.0
        muscle_change = -0.01 # Atrophy if inactive
        cardio_change = -0.1 # Decay
        
        if action == 0: # High Intensity
            weight_change = -0.1
            fatigue_change = 20.0
            muscle_change = 0.05
            cardio_change = 1.0
            motivation_change = 2.0 if self.fatigue < 50 else -5.0
            
        elif action == 1: # Moderate
            weight_change = -0.05
            fatigue_change = 10.0
            muscle_change = 0.02
            cardio_change = 0.5
            motivation_change = 1.0
            
        elif action == 2: # Light
            weight_change = -0.01
            fatigue_change = -2.0
            motivation_change = 0.5
            
        elif action == 3: # Rest
            fatigue_change = -15.0
            motivation_change = -1.0 # Boredom? Or recovery? Let's say slight boredom if too much rest
            
        elif action == 4: # Diet Cut
            weight_change = -0.15
            fatigue_change = 5.0 # Hangry/Low energy
            motivation_change = -3.0
            muscle_change = -0.02 # Risk of losing muscle
            
        # Apply changes with some noise
        self.weight += weight_change + np.random.normal(0, 0.01)
        self.fatigue = np.clip(self.fatigue + fatigue_change + np.random.normal(0, 1), 0, 100)
        self.motivation = np.clip(self.motivation + motivation_change + np.random.normal(0, 1), 0, 100)
        self.muscle_mass += muscle_change
        self.cardio_level = np.clip(self.cardio_level + cardio_change, 0, 100)
        
        # Goal specific motivation boost
        if self._is_aligned_with_goal(action, current_goal):
            self.motivation += 2.0
            
        return {
            "weight": self.weight,
            "fatigue": self.fatigue,
            "motivation": self.motivation,
            "muscle_mass": self.muscle_mass,
            "cardio_level": self.cardio_level
        }

    def _is_aligned_with_goal(self, action, goal):
        if goal == Goal.WEIGHT_LOSS and action in [0, 1, 4]: return True
        if goal == Goal.MUSCLE_GAIN and action in [0, 1]: return True # Diet cut is bad for muscle
        if goal == Goal.ENDURANCE and action in [0, 1]: return True
        if goal == Goal.MAINTENANCE and action in [1, 2]: return True
        return False
