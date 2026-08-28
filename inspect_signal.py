import os
import traci

SUMO_CONFIG = os.path.join(
    "simulation",
    "simulation.sumocfg"
)

sumo_cmd = [
    "sumo",
    "-c",
    SUMO_CONFIG
]

print("=" * 70)
print("ATLAS - SUMO TRAFFIC LIGHT INSPECTOR")
print("=" * 70)

traci.start(sumo_cmd)

try:
    traffic_lights = traci.trafficlight.getIDList()

    print("\nTraffic lights found:")
    print(traffic_lights)

    for tl_id in traffic_lights:

        print("\n" + "-" * 70)
        print(f"Traffic Light: {tl_id}")

        logics = traci.trafficlight.getAllProgramLogics(
            tl_id
        )

        for program_index, logic in enumerate(logics):

            print(f"\nProgram {program_index}")
            print(f"Program ID: {logic.programID}")
            print(f"Current Phase Index: {logic.currentPhaseIndex}")

            print("\nPhases:")

            for phase_index, phase in enumerate(logic.phases):

                print(
                    f"  Phase {phase_index}: "
                    f"duration={phase.duration:.1f}s | "
                    f"state={phase.state}"
                )

finally:

    traci.close()

    print("\n" + "=" * 70)
    print("Inspection finished.")
    print("=" * 70)