import os

import gymnasium as gym
import numpy as np
from gymnasium import spaces
import traci


# ============================================================
# CONFIGURATION
# ============================================================

SUMO_CONFIG = os.path.join(
    "simulation",
    "simulation.sumocfg"
)

SIMULATION_STEPS = 600
DECISION_INTERVAL = 10

NS_GREEN_PHASE = 0
EW_GREEN_PHASE = 2

MIN_GREEN = 20
MAX_GREEN = 60


# ============================================================
# RL ENVIRONMENT
# ============================================================

class TrafficSignalEnv(gym.Env):

    metadata = {
        "render_modes": []
    }

    def __init__(self):

        super().__init__()

        # Actions:
        # 0 = keep current phase
        # 1 = switch to NS
        # 2 = switch to EW
        self.action_space = spaces.Discrete(3)

        # Observation:
        # North, South, East, West, Phase
        self.observation_space = spaces.Box(
            low=np.array(
                [0, 0, 0, 0, 0],
                dtype=np.float32
            ),
            high=np.array(
                [1, 1, 1, 1, 1],
                dtype=np.float32
            ),
            dtype=np.float32
        )

        self.tl_id = None
        self.step_count = 0

        self.current_phase = NS_GREEN_PHASE

        self.previous_queue = 0.0
        self.previous_waiting = 0.0

        self.sumo_running = False

    # ========================================================
    # SAFELY CLOSE CURRENT SUMO
    # ========================================================

    def _close_sumo(self):

        if not self.sumo_running:
            return

        try:
            traci.close()
        except Exception:
            pass

        self.sumo_running = False
        self.tl_id = None

    # ========================================================
    # START SUMO
    # ========================================================

    def _start_sumo(self):

        # Always close any old connection first
        self._close_sumo()

        sumo_cmd = [
            "sumo",
            "-c",
            SUMO_CONFIG,
            "--start",
            "--quit-on-end"
        ]

        traci.start(
            sumo_cmd
        )

        self.sumo_running = True

        traffic_lights = (
            traci.trafficlight.getIDList()
        )

        if not traffic_lights:

            self._close_sumo()

            raise RuntimeError(
                "No traffic light found in SUMO."
            )

        self.tl_id = traffic_lights[0]

    # ========================================================
    # TRAFFIC
    # ========================================================

    def _get_traffic(self):

        north = traci.edge.getLastStepVehicleNumber(
            "N_C"
        )

        south = traci.edge.getLastStepVehicleNumber(
            "S_C"
        )

        east = traci.edge.getLastStepVehicleNumber(
            "E_C"
        )

        west = traci.edge.getLastStepVehicleNumber(
            "W_C"
        )

        return (
            float(north),
            float(south),
            float(east),
            float(west)
        )

    # ========================================================
    # QUEUE
    # ========================================================

    def _get_queue(self):

        queue = 0

        for vehicle_id in traci.vehicle.getIDList():

            speed = traci.vehicle.getSpeed(
                vehicle_id
            )

            if speed < 0.1:
                queue += 1

        return float(queue)

    # ========================================================
    # WAITING TIME
    # ========================================================

    def _get_waiting(self):

        waiting = 0.0

        for vehicle_id in traci.vehicle.getIDList():

            waiting += (
                traci.vehicle.getAccumulatedWaitingTime(
                    vehicle_id
                )
            )

        return float(waiting)

    # ========================================================
    # OBSERVATION
    # ========================================================

    def _get_observation(self):

        north, south, east, west = (
            self._get_traffic()
        )

        scale = 100.0

        phase_value = (
            1.0
            if self.current_phase == EW_GREEN_PHASE
            else 0.0
        )

        return np.array(
            [
                min(north / scale, 1.0),
                min(south / scale, 1.0),
                min(east / scale, 1.0),
                min(west / scale, 1.0),
                phase_value
            ],
            dtype=np.float32
        )

    # ========================================================
    # APPLY ACTION
    # ========================================================

    def _apply_action(self, action):

        # Keep current signal
        if action == 0:
            return

        if action == 1:
            target_phase = NS_GREEN_PHASE
        else:
            target_phase = EW_GREEN_PHASE

        if target_phase != self.current_phase:

            traci.trafficlight.setPhase(
                self.tl_id,
                target_phase
            )

            traci.trafficlight.setPhaseDuration(
                self.tl_id,
                30
            )

            self.current_phase = target_phase

    # ========================================================
    # RESET
    # ========================================================

    def reset(
        self,
        *,
        seed=None,
        options=None
    ):

        super().reset(
            seed=seed
        )

        # Reset all internal state
        self.step_count = 0

        self.current_phase = NS_GREEN_PHASE

        self.previous_queue = 0.0
        self.previous_waiting = 0.0

        # IMPORTANT:
        # Always start a fresh SUMO connection
        self._start_sumo()

        # Initial phase
        traci.trafficlight.setPhase(
            self.tl_id,
            NS_GREEN_PHASE
        )

        traci.trafficlight.setPhaseDuration(
            self.tl_id,
            30
        )

        # Let traffic enter
        for _ in range(3):

            if (
                traci.simulation.getMinExpectedNumber()
                <= 0
            ):
                break

            traci.simulationStep()

        self.previous_queue = (
            self._get_queue()
        )

        self.previous_waiting = (
            self._get_waiting()
        )

        observation = (
            self._get_observation()
        )

        return observation, {}

    # ========================================================
    # STEP
    # ========================================================

    def step(self, action):

        if not self.sumo_running:

            raise RuntimeError(
                "SUMO is not running."
            )

        # Apply selected RL action
        self._apply_action(
            int(action)
        )

        # Advance SUMO
        for _ in range(
            DECISION_INTERVAL
        ):

            if (
                traci.simulation.getMinExpectedNumber()
                <= 0
            ):
                break

            traci.simulationStep()

        self.step_count += (
            DECISION_INTERVAL
        )

        # Current metrics
        queue = self._get_queue()

        waiting = self._get_waiting()

        arrived = (
            traci.simulation.getArrivedNumber()
        )

        # ----------------------------------------------------
        # REWARD
        # ----------------------------------------------------

        queue_change = (
            self.previous_queue
            - queue
        )

        waiting_change = (
            self.previous_waiting
            - waiting
        )

        reward = (
            2.0 * queue_change
            + 0.05 * waiting_change
            + 0.5 * arrived
            - 0.5 * queue
        )

        self.previous_queue = queue
        self.previous_waiting = waiting

        # End episode
        finished = (
            traci.simulation.getMinExpectedNumber()
            <= 0
        )

        terminated = (
            self.step_count >= SIMULATION_STEPS
            or finished
        )

        truncated = False

        observation = (
            self._get_observation()
        )

        info = {
            "queue": queue,
            "waiting": waiting,
            "arrived": arrived,
            "phase": self.current_phase
        }

        if terminated or truncated:

            self._close_sumo()

        return (
            observation,
            float(reward),
            terminated,
            truncated,
            info
        )

    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):

        self._close_sumo()