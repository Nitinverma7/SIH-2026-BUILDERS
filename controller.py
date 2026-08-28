import os
import time

import requests
import traci


# ============================================================
# CONFIGURATION
# ============================================================

SUMO_CONFIG = os.path.join(
    "simulation",
    "simulation.sumocfg"
)

FASTAPI_URL = (
    "http://127.0.0.1:8000/api/traffic/update"
)

SIMULATION_STEPS = 600

MIN_GREEN = 20
MAX_GREEN = 60

DECISION_INTERVAL = 30


# ============================================================
# SEND DATA TO FASTAPI
# ============================================================

def send_to_dashboard(data):

    try:

        response = requests.post(
            FASTAPI_URL,
            json=data,
            timeout=0.5
        )

        if response.status_code != 200:

            print(
                f"Dashboard update failed: "
                f"{response.status_code}"
            )

    except requests.RequestException:

        # Don't stop the SUMO simulation
        # just because the dashboard is unavailable.
        pass


# ============================================================
# CALCULATE GREEN TIME
# ============================================================

def calculate_green_time(
    heavy_traffic,
    light_traffic
):

    total = (
        heavy_traffic
        + light_traffic
    )

    if total <= 0:
        return 30.0

    difference_ratio = (
        heavy_traffic
        - light_traffic
    ) / total

    green_time = (
        30.0
        + (30.0 * difference_ratio)
    )

    return max(
        MIN_GREEN,
        min(MAX_GREEN, green_time)
    )


# ============================================================
# READ TRAFFIC
# ============================================================

def get_traffic_state():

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

    return {
        "North": north,
        "South": south,
        "East": east,
        "West": west
    }


# ============================================================
# START SUMO
# ============================================================

sumo_cmd = [
    "sumo-gui",
    "-c",
    SUMO_CONFIG,
    "--start"
]

print("=" * 80)
print("ATLAS - LIVE SUMO TRAFFIC CONTROLLER")
print("=" * 80)

print("\nStarting SUMO...")

traci.start(sumo_cmd)


try:

    traffic_lights = (
        traci.trafficlight.getIDList()
    )

    if not traffic_lights:

        raise RuntimeError(
            "No traffic light found."
        )

    tl_id = traffic_lights[0]

    print(
        f"Traffic Light ID: {tl_id}"
    )

    print(
        "Dashboard API:",
        FASTAPI_URL
    )

    print("-" * 80)

    # --------------------------------------------------------
    # ACTUAL SUMO SIGNAL PROGRAM
    #
    # Phase 0 = NS green
    # Phase 1 = NS yellow
    # Phase 2 = EW green
    # Phase 3 = EW yellow
    # --------------------------------------------------------

    NS_GREEN_PHASE = 0
    EW_GREEN_PHASE = 2

    # --------------------------------------------------------
    # MAIN LOOP
    # --------------------------------------------------------

    for step in range(
        SIMULATION_STEPS
    ):

        traci.simulationStep()

        # ----------------------------------------------------
        # READ TRAFFIC
        # ----------------------------------------------------

        traffic = get_traffic_state()

        ns_traffic = (
            traffic["North"]
            + traffic["South"]
        )

        ew_traffic = (
            traffic["East"]
            + traffic["West"]
        )

        # ----------------------------------------------------
        # ADAPTIVE DECISION
        # ----------------------------------------------------

        if step % DECISION_INTERVAL == 0:

            if ns_traffic > ew_traffic:

                priority = "North-South"

                target_phase = (
                    NS_GREEN_PHASE
                )

                green_time = calculate_green_time(
                    ns_traffic,
                    ew_traffic
                )

            elif ew_traffic > ns_traffic:

                priority = "East-West"

                target_phase = (
                    EW_GREEN_PHASE
                )

                green_time = calculate_green_time(
                    ew_traffic,
                    ns_traffic
                )

            else:

                priority = "Balanced"

                current_phase = (
                    traci.trafficlight.getPhase(
                        tl_id
                    )
                )

                if current_phase in [
                    NS_GREEN_PHASE,
                    1
                ]:

                    target_phase = (
                        NS_GREEN_PHASE
                    )

                else:

                    target_phase = (
                        EW_GREEN_PHASE
                    )

                green_time = 30.0

            # ------------------------------------------------
            # APPLY SIGNAL DECISION
            # ------------------------------------------------

            traci.trafficlight.setPhase(
                tl_id,
                target_phase
            )

            traci.trafficlight.setPhaseDuration(
                tl_id,
                green_time
            )

        else:

            priority = (
                "North-South"
                if traci.trafficlight.getPhase(
                    tl_id
                ) == NS_GREEN_PHASE
                else "East-West"
            )

            green_time = (
                traci.trafficlight.getNextSwitch(
                    tl_id
                )
                - traci.simulation.getTime()
            )

        # ----------------------------------------------------
        # CURRENT PHASE AFTER CONTROL
        # ----------------------------------------------------

        current_phase = (
            traci.trafficlight.getPhase(
                tl_id
            )
        )

        # ----------------------------------------------------
        # SEND REAL DATA TO FASTAPI
        # ----------------------------------------------------

        dashboard_data = {

    "north": traffic["North"],
    "south": traffic["South"],
    "east": traffic["East"],
    "west": traffic["West"],

    "ns_traffic": ns_traffic,
    "ew_traffic": ew_traffic,

    "priority": priority,

    "green_time": round(
        float(green_time),
        1
    ),

    "phase": current_phase,

    "source": "simulation"
}

        send_to_dashboard(
            dashboard_data
        )

        # ----------------------------------------------------
        # TERMINAL LOG
        # ----------------------------------------------------

        if step % 10 == 0:

            print(
                f"Step {step:3d} | "
                f"N={traffic['North']:3d} | "
                f"S={traffic['South']:3d} | "
                f"E={traffic['East']:3d} | "
                f"W={traffic['West']:3d} | "
                f"NS={ns_traffic:4d} | "
                f"EW={ew_traffic:4d} | "
                f"Priority={priority:12s} | "
                f"Green={float(green_time):5.1f}s | "
                f"Phase={current_phase}"
            )

finally:

    traci.close()

    print("\n" + "=" * 80)
    print("Simulation finished.")
    print("=" * 80)