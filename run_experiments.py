import csv
import os
import subprocess
import sys


# ============================================================
# CONFIGURATION
# ============================================================

RESULTS_FILE = "experiment_results.csv"

scenarios = [
    ("Balanced", 600, 600, 600, 600),
    ("NS_Heavy", 1000, 900, 250, 200),
    ("EW_Heavy", 250, 200, 1000, 900),
]


# ============================================================
# CREATE ROUTES FILE
# ============================================================

def update_routes(n1, s1, e1, w1, n2, s2, e2, w2):
    """
    Create routes.rou.xml with two traffic periods.

    n1/s1/e1/w1 = traffic demand during first period
    n2/s2/e2/w2 = traffic demand during second period
    """

    routes_path = os.path.join(
        "simulation",
        "routes.rou.xml"
    )

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>

<routes>

    <!-- ================================================= -->
    <!-- VEHICLE TYPE                                     -->
    <!-- ================================================= -->

    <vType id="car"
           accel="2.6"
           decel="4.5"
           sigma="0.5"
           length="5"
           minGap="2.5"
           maxSpeed="13.89"/>


    <!-- ================================================= -->
    <!-- ROUTES FROM NORTH                               -->
    <!-- ================================================= -->

    <route id="N_S" edges="N_C C_S"/>
    <route id="N_E" edges="N_C C_E"/>
    <route id="N_W" edges="N_C C_W"/>


    <!-- ================================================= -->
    <!-- ROUTES FROM SOUTH                               -->
    <!-- ================================================= -->

    <route id="S_N" edges="S_C C_N"/>
    <route id="S_E" edges="S_C C_E"/>
    <route id="S_W" edges="S_C C_W"/>


    <!-- ================================================= -->
    <!-- ROUTES FROM EAST                                -->
    <!-- ================================================= -->

    <route id="E_W" edges="E_C C_W"/>
    <route id="E_N" edges="E_C C_N"/>
    <route id="E_S" edges="E_C C_S"/>


    <!-- ================================================= -->
    <!-- ROUTES FROM WEST                                -->
    <!-- ================================================= -->

    <route id="W_E" edges="W_C C_E"/>
    <route id="W_N" edges="W_C C_N"/>
    <route id="W_S" edges="W_C C_S"/>


    <!-- ================================================= -->
    <!-- FIRST PERIOD: 0 - 300 sec                      -->
    <!-- ================================================= -->

    <!-- NORTH -->

    <flow id="N1"
          type="car"
          route="N_S"
          begin="0"
          end="300"
          vehsPerHour="{n1 * 0.50}"/>

    <flow id="N2"
          type="car"
          route="N_E"
          begin="0"
          end="300"
          vehsPerHour="{n1 * 0.25}"/>

    <flow id="N3"
          type="car"
          route="N_W"
          begin="0"
          end="300"
          vehsPerHour="{n1 * 0.25}"/>


    <!-- SOUTH -->

    <flow id="S1"
          type="car"
          route="S_N"
          begin="0"
          end="300"
          vehsPerHour="{s1 * 0.50}"/>

    <flow id="S2"
          type="car"
          route="S_E"
          begin="0"
          end="300"
          vehsPerHour="{s1 * 0.25}"/>

    <flow id="S3"
          type="car"
          route="S_W"
          begin="0"
          end="300"
          vehsPerHour="{s1 * 0.25}"/>


    <!-- EAST -->

    <flow id="E1"
          type="car"
          route="E_W"
          begin="0"
          end="300"
          vehsPerHour="{e1 * 0.50}"/>

    <flow id="E2"
          type="car"
          route="E_N"
          begin="0"
          end="300"
          vehsPerHour="{e1 * 0.25}"/>

    <flow id="E3"
          type="car"
          route="E_S"
          begin="0"
          end="300"
          vehsPerHour="{e1 * 0.25}"/>


    <!-- WEST -->

    <flow id="W1"
          type="car"
          route="W_E"
          begin="0"
          end="300"
          vehsPerHour="{w1 * 0.50}"/>

    <flow id="W2"
          type="car"
          route="W_N"
          begin="0"
          end="300"
          vehsPerHour="{w1 * 0.25}"/>

    <flow id="W3"
          type="car"
          route="W_S"
          begin="0"
          end="300"
          vehsPerHour="{w1 * 0.25}"/>


    <!-- ================================================= -->
    <!-- SECOND PERIOD: 300 - 600 sec                   -->
    <!-- ================================================= -->

    <!-- NORTH -->

    <flow id="N4"
          type="car"
          route="N_S"
          begin="300"
          end="600"
          vehsPerHour="{n2 * 0.50}"/>

    <flow id="N5"
          type="car"
          route="N_E"
          begin="300"
          end="600"
          vehsPerHour="{n2 * 0.25}"/>

    <flow id="N6"
          type="car"
          route="N_W"
          begin="300"
          end="600"
          vehsPerHour="{n2 * 0.25}"/>


    <!-- SOUTH -->

    <flow id="S4"
          type="car"
          route="S_N"
          begin="300"
          end="600"
          vehsPerHour="{s2 * 0.50}"/>

    <flow id="S5"
          type="car"
          route="S_E"
          begin="300"
          end="600"
          vehsPerHour="{s2 * 0.25}"/>

    <flow id="S6"
          type="car"
          route="S_W"
          begin="300"
          end="600"
          vehsPerHour="{s2 * 0.25}"/>


    <!-- EAST -->

    <flow id="E4"
          type="car"
          route="E_W"
          begin="300"
          end="600"
          vehsPerHour="{e2 * 0.50}"/>

    <flow id="E5"
          type="car"
          route="E_N"
          begin="300"
          end="600"
          vehsPerHour="{e2 * 0.25}"/>

    <flow id="E6"
          type="car"
          route="E_S"
          begin="300"
          end="600"
          vehsPerHour="{e2 * 0.25}"/>


    <!-- WEST -->

    <flow id="W4"
          type="car"
          route="W_E"
          begin="300"
          end="600"
          vehsPerHour="{w2 * 0.50}"/>

    <flow id="W5"
          type="car"
          route="W_N"
          begin="300"
          end="600"
          vehsPerHour="{w2 * 0.25}"/>

    <flow id="W6"
          type="car"
          route="W_S"
          begin="300"
          end="600"
          vehsPerHour="{w2 * 0.25}"/>

</routes>
'''

    with open(
        routes_path,
        "w",
        encoding="utf-8"
    ) as file:
        file.write(xml)


# ============================================================
# PARSE NUMERIC VALUES
# ============================================================

def extract_numbers(line):
    """
    Extract numeric values from a line safely.

    Example:
        Waiting Time : 90.48 12.05
    returns:
        [90.48, 12.05]
    """

    numbers = []

    for part in line.replace(":", " ").split():

        try:
            numbers.append(float(part))

        except ValueError:
            continue

    return numbers


# ============================================================
# RUN EXPERIMENTS
# ============================================================

def run_benchmark():

    results = []

    for name, n, s, e, w in scenarios:

        print("\n" + "=" * 70)
        print(f"SCENARIO: {name}")
        print("=" * 70)

        # Keep the same traffic pattern in both halves
        update_routes(
            n,
            s,
            e,
            w,
            n,
            s,
            e,
            w
        )

        print("Running benchmark...\n")

        process = subprocess.run(
            [
                sys.executable,
                "benchmark.py"
            ],
            capture_output=True,
            text=True
        )

        # Show benchmark output
        print(process.stdout)

        if process.returncode != 0:

            print(
                "\nBenchmark returned an error."
            )

            print(
                process.stderr
            )

            continue


        # ====================================================
        # INITIALIZE RESULTS
        # ====================================================

        fixed_wait = None
        adaptive_wait = None

        fixed_queue = None
        adaptive_queue = None

        fixed_throughput = None
        adaptive_throughput = None


        # ====================================================
        # PARSE OUTPUT
        # ====================================================

        lines = process.stdout.splitlines()

        for line in lines:

            stripped = line.strip()

            # ------------------------------------------------
            # WAITING TIME
            # ------------------------------------------------

            if stripped.startswith(
                "Waiting Time"
            ):

                numbers = extract_numbers(
                    stripped
                )

                if len(numbers) >= 2:

                    fixed_wait = numbers[-2]
                    adaptive_wait = numbers[-1]


            # ------------------------------------------------
            # QUEUE LENGTH
            # ------------------------------------------------

            elif stripped.startswith(
                "Queue Length"
            ):

                numbers = extract_numbers(
                    stripped
                )

                if len(numbers) >= 2:

                    fixed_queue = numbers[-2]
                    adaptive_queue = numbers[-1]


            # ------------------------------------------------
            # THROUGHPUT
            # ------------------------------------------------

            elif stripped.startswith(
                "Throughput"
            ):

                numbers = extract_numbers(
                    stripped
                )

                if len(numbers) >= 2:

                    fixed_throughput = int(
                        numbers[-2]
                    )

                    adaptive_throughput = int(
                        numbers[-1]
                    )


        # ====================================================
        # SAVE SCENARIO RESULT
        # ====================================================

        results.append({
            "scenario": name,

            "fixed_waiting": fixed_wait,
            "adaptive_waiting": adaptive_wait,

            "fixed_queue": fixed_queue,
            "adaptive_queue": adaptive_queue,

            "fixed_throughput": fixed_throughput,
            "adaptive_throughput": adaptive_throughput
        })


    # ========================================================
    # WRITE CSV
    # ========================================================

    with open(
        RESULTS_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "scenario",
            "fixed_waiting",
            "adaptive_waiting",
            "fixed_queue",
            "adaptive_queue",
            "fixed_throughput",
            "adaptive_throughput"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)


    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    print("\n" + "=" * 70)
    print("EXPERIMENTS COMPLETE")
    print("=" * 70)

    print(
        f"Results saved to: {RESULTS_FILE}"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    run_benchmark()