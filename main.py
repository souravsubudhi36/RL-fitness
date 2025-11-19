from envs.fitness_env import FitnessEnv
from agents.random_agent import RandomAgent
import time

def main():
    env = FitnessEnv()
    agent = RandomAgent(env.action_space)
    
    obs, _ = env.reset()
    total_reward = 0
    
    print("Starting Fitness Agent Simulation...")
    print("-" * 50)
    
    for _ in range(30): # Run for one episode
        action = agent.act(obs)
        
        # Map action to text for display
        action_names = ["High Intensity", "Moderate", "Light", "Rest", "Diet Cut"]
        print(f"\nAction: {action_names[action]}")
        
        obs, reward, terminated, truncated, info = env.step(action)
        env.render()
        print(f"Reward: {reward:.2f}")
        
        total_reward += reward
        
        if terminated or truncated:
            break
            
        # time.sleep(0.5) # Optional: slow down to read
        
    print("-" * 50)
    print(f"Simulation Finished. Total Reward: {total_reward:.2f}")

if __name__ == "__main__":
    main()
