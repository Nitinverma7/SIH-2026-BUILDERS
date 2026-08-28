from stable_baselines3 import DQN
from stable_baselines3.common.env_checker import check_env

from rl_environment import TrafficSignalEnv


# ============================================================
# CREATE ENVIRONMENT
# ============================================================

env = TrafficSignalEnv()


# ============================================================
# CHECK ENVIRONMENT
# ============================================================

print("=" * 70)
print("CHECKING RL ENVIRONMENT")
print("=" * 70)

check_env(
    env,
    warn=True
)

print("Environment check completed.")


# ============================================================
# CREATE DQN
# ============================================================

model = DQN(
    policy="MlpPolicy",
    env=env,

    learning_rate=1e-3,

    buffer_size=5000,

    learning_starts=500,

    batch_size=64,

    gamma=0.95,

    train_freq=4,

    target_update_interval=500,

    exploration_fraction=0.30,

    exploration_final_eps=0.05,

    verbose=1,

    policy_kwargs=dict(
        net_arch=[64, 64]
    )
)


# ============================================================
# TRAIN
# ============================================================

print("=" * 70)
print("STARTING DQN TRAINING")
print("=" * 70)

model.learn(
    total_timesteps=5000
)


# ============================================================
# SAVE
# ============================================================

model.save(
    "atlas_dqn"
)

print("=" * 70)
print("TRAINING COMPLETE")
print("=" * 70)

print(
    "Model saved as: atlas_dqn.zip"
)

env.close()