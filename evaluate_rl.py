from stable_baselines3 import DQN

from rl_environment import TrafficSignalEnv


MODEL_PATH = "atlas_dqn"


# ============================================================
# LOAD MODEL
# ============================================================

print("=" * 70)
print("ATLAS RL EVALUATION")
print("=" * 70)

model = DQN.load(
    MODEL_PATH
)


# ============================================================
# ENVIRONMENT
# ============================================================

env = TrafficSignalEnv()

observation, info = env.reset()


total_reward = 0.0

step = 0


# ============================================================
# RUN RL CONTROLLER
# ============================================================

while True:

    action, _states = model.predict(
        observation,
        deterministic=True
    )

    observation, reward, terminated, truncated, info = (
        env.step(action)
    )

    total_reward += reward

    step += 1

    print(
        f"Step {step:3d} | "
        f"Action={int(action)} | "
        f"Reward={reward:8.2f} | "
        f"Queue={info['queue']:6.1f} | "
        f"Waiting={info['waiting']:8.1f} | "
        f"Phase={info['phase']}"
    )

    if terminated or truncated:
        break


# ============================================================
# RESULT
# ============================================================

print("\n" + "=" * 70)
print("RL EVALUATION COMPLETE")
print("=" * 70)

print(
    f"Total Reward: {total_reward:.2f}"
)

env.close()