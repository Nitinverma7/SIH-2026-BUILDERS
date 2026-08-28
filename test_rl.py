from rl_environment import TrafficSignalEnv


env = TrafficSignalEnv()

observation, info = env.reset()

print("Initial observation:")
print(observation)

for step in range(5):

    action = env.action_space.sample()

    observation, reward, terminated, truncated, info = (
        env.step(action)
    )

    print(
        f"Step {step + 1} | "
        f"Action={action} | "
        f"Reward={reward:.2f} | "
        f"Queue={info['queue']:.1f} | "
        f"Waiting={info['waiting']:.1f} | "
        f"Phase={info['phase']}"
    )

    if terminated or truncated:
        break

env.close()

print("RL environment test completed.")