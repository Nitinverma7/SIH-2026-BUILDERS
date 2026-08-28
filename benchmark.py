import os
import traci

SUMO_CONFIG = os.path.join(
    "simulation",
    "simulation.sumocfg"
)

SIMULATION_STEPS = 1200


def run_simulation(adaptive=False):

    name = "ADAPTIVE CONTROL" if adaptive else "FIXED-TIME CONTROL"

    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

    sumo_cmd = [
        "sumo",
        "-c",
        SUMO_CONFIG,
        "--seed",
        "42"
    ]

    traci.start(sumo_cmd)

    total_waiting_seconds = 0.0
    total_queue = 0
    total_arrived = 0

    # Store the previous accumulated waiting time
    previous_waiting = {}

    try:

        traffic_lights = traci.trafficlight.getIDList()

        if not traffic_lights:
            raise RuntimeError("No traffic light found.")

        tl_id = traffic_lights[0]

        for step in range(SIMULATION_STEPS):

            traci.simulationStep()

            # =================================================
            # ADAPTIVE CONTROL
            # =================================================

            if adaptive:

                north = traci.edge.getLastStepVehicleNumber("N_C")
                south = traci.edge.getLastStepVehicleNumber("S_C")
                east = traci.edge.getLastStepVehicleNumber("E_C")
                west = traci.edge.getLastStepVehicleNumber("W_C")

                ns = north + south
                ew = east + west

                if ns > ew:

                    target_phase = 0

                    difference = ns - ew

                    green_time = max(
                        15,
                        min(60, 30 + difference)
                    )

                elif ew > ns:

                    target_phase = 2

                    difference = ew - ns

                    green_time = max(
                        15,
                        min(60, 30 + difference)
                    )

                else:

                    target_phase = traci.trafficlight.getPhase(
                        tl_id
                    )

                    green_time = 30

                current_phase = traci.trafficlight.getPhase(
                    tl_id
                )

                if current_phase != target_phase:

                    traci.trafficlight.setPhase(
                        tl_id,
                        target_phase
                    )

                    traci.trafficlight.setPhaseDuration(
                        tl_id,
                        green_time
                    )

            # =================================================
            # WAITING-TIME MEASUREMENT
            # =================================================

            vehicles = traci.vehicle.getIDList()

            current_waiting = {}

            for vehicle_id in vehicles:

                accumulated = (
                    traci.vehicle.getAccumulatedWaitingTime(
                        vehicle_id
                    )
                )

                current_waiting[vehicle_id] = accumulated

                old_value = previous_waiting.get(
                    vehicle_id,
                    accumulated
                )

                # Only count NEW waiting accumulated
                waiting_increment = max(
                    0,
                    accumulated - old_value
                )

                total_waiting_seconds += waiting_increment

            previous_waiting = current_waiting

            # =================================================
            # QUEUE MEASUREMENT
            # =================================================

            queue_now = 0

            for vehicle_id in vehicles:

                speed = traci.vehicle.getSpeed(
                    vehicle_id
                )

                if speed < 0.1:
                    queue_now += 1

            total_queue += queue_now

            # =================================================
            # THROUGHPUT
            # =================================================

            arrived_this_step = (
                traci.simulation.getArrivedNumber()
            )

            total_arrived += arrived_this_step

        # =====================================================
        # FINAL METRICS
        # =====================================================

        average_queue = (
            total_queue / SIMULATION_STEPS
        )

        if total_arrived > 0:

            average_waiting = (
                total_waiting_seconds / total_arrived
            )

        else:

            average_waiting = 0.0

        print(
            f"Average Waiting Time : "
            f"{average_waiting:.2f} sec/vehicle"
        )

        print(
            f"Average Queue Length : "
            f"{average_queue:.2f} vehicles"
        )

        print(
            f"Throughput           : "
            f"{total_arrived} vehicles"
        )

        return {
            "waiting_time": average_waiting,
            "queue_length": average_queue,
            "throughput": total_arrived
        }

    finally:

        traci.close()


# =============================================================
# RUN BOTH CONTROLLERS
# =============================================================

if __name__ == "__main__":

    fixed = run_simulation(adaptive=False)

    adaptive = run_simulation(adaptive=True)

    print("\n" + "=" * 65)
    print("FINAL COMPARISON")
    print("=" * 65)

    print(
        f"{'Metric':<25}"
        f"{'Fixed':>15}"
        f"{'Adaptive':>15}"
    )

    print("-" * 65)

    print(
        f"{'Waiting Time':<25}"
        f"{fixed['waiting_time']:>15.2f}"
        f"{adaptive['waiting_time']:>15.2f}"
    )

    print(
        f"{'Queue Length':<25}"
        f"{fixed['queue_length']:>15.2f}"
        f"{adaptive['queue_length']:>15.2f}"
    )

    print(
        f"{'Throughput':<25}"
        f"{fixed['throughput']:>15}"
        f"{adaptive['throughput']:>15}"
    )

    # =========================================================
    # IMPROVEMENT %
    # =========================================================

    if fixed["waiting_time"] > 0:

        wait_improvement = (
            (fixed["waiting_time"]
             - adaptive["waiting_time"])
            / fixed["waiting_time"]
        ) * 100

    else:

        wait_improvement = 0

    if fixed["queue_length"] > 0:

        queue_improvement = (
            (fixed["queue_length"]
             - adaptive["queue_length"])
            / fixed["queue_length"]
        ) * 100

    else:

        queue_improvement = 0

    if fixed["throughput"] > 0:

        throughput_improvement = (
            (adaptive["throughput"]
             - fixed["throughput"])
            / fixed["throughput"]
        ) * 100

    else:

        throughput_improvement = 0

    print("\nIMPROVEMENT")

    print(
        f"Waiting Time Reduction : "
        f"{wait_improvement:+.2f}%"
    )

    print(
        f"Queue Reduction        : "
        f"{queue_improvement:+.2f}%"
    )

    print(
        f"Throughput Increase    : "
        f"{throughput_improvement:+.2f}%"
    )