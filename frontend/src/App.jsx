import { useEffect, useState } from "react";
import "./App.css";
import results from "./results.js";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [traffic, setTraffic] = useState({
    north: 0,
    south: 0,
    east: 0,
    west: 0,
    ns_traffic: 0,
    ew_traffic: 0,
    priority: "Connecting...",
    green_time: 0,
    phase: 0,
    source: "simulation",
    connected_to_source: false,
  });

  const [connected, setConnected] = useState(false);
  const [selectedMode, setSelectedMode] = useState("simulation");

  const [selectedScenario, setSelectedScenario] =
    useState("NS_Heavy");

  const selectedResults =
    results[selectedScenario];

  useEffect(() => {
    const socket = new WebSocket(
      "ws://127.0.0.1:8000/ws/traffic"
    );

    socket.onopen = () => {
      console.log("WebSocket connected");
      setConnected(true);
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        console.log("Live data:", data);

        setTraffic((previous) => ({
          ...previous,
          ...data,
        }));

        if (data.source) {
          setSelectedMode(data.source);
        }

        setConnected(true);
      } catch (error) {
        console.error(
          "Invalid WebSocket data:",
          error
        );
      }
    };

    socket.onerror = (error) => {
      console.error(
        "WebSocket error:",
        error
      );

      setConnected(false);
    };

    socket.onclose = () => {
      console.log(
        "WebSocket disconnected"
      );

      setConnected(false);
    };

    return () => {
      socket.close();
    };
  }, []);

  async function changeMode(mode) {
    try {
      const response = await fetch(
        `${API_URL}/api/mode/${mode}`,
        {
          method: "POST",
        }
      );

      const data = await response.json();

      console.log("Mode changed:", data);

      if (data.status === "mode_changed") {
        setSelectedMode(mode);

        setTraffic((previous) => ({
          ...previous,
          source: mode,
          connected_to_source: false,
        }));
      }
    } catch (error) {
      console.error(
        "Could not change mode:",
        error
      );
    }
  }

  const waitingImprovement =
    selectedResults.fixed_waiting > 0
      ? (
          (
            (
              selectedResults.fixed_waiting -
              selectedResults.adaptive_waiting
            ) /
            selectedResults.fixed_waiting
          ) *
          100
        ).toFixed(2)
      : "0.00";

  const queueImprovement =
    selectedResults.fixed_queue > 0
      ? (
          (
            (
              selectedResults.fixed_queue -
              selectedResults.adaptive_queue
            ) /
            selectedResults.fixed_queue
          ) *
          100
        ).toFixed(2)
      : "0.00";

  const throughputImprovement =
    selectedResults.fixed_throughput > 0
      ? (
          (
            (
              selectedResults.adaptive_throughput -
              selectedResults.fixed_throughput
            ) /
            selectedResults.fixed_throughput
          ) *
          100
        ).toFixed(2)
      : "0.00";

  return (
    <div className="dashboard">

      {/* =====================================================
          HEADER
          ===================================================== */}

      <header className="header">

        <div>
          <h1>ATLAS</h1>

          <p>
            AI-Based Urban Traffic Signal Optimization
          </p>

          <div className="mode-badge">
            MODE:{" "}
            {selectedMode === "camera"
              ? "CAMERA"
              : "SIMULATION"}
          </div>
        </div>

        <div
          className={`status ${
            connected
              ? "online"
              : "offline"
          }`}
        >
          <span className="status-dot"></span>

          {connected
            ? "SYSTEM CONNECTED"
            : "SYSTEM DISCONNECTED"}
        </div>

      </header>


      {/* =====================================================
          MODE SELECTOR
          ===================================================== */}

      <section>

        <div className="section-title">

          <h2>
            Data Source
          </h2>

          <span>
            Select Input
          </span>

        </div>

        <div className="mode-selector">

          <button
            className={
              selectedMode === "simulation"
                ? "mode-button active"
                : "mode-button"
            }
            onClick={() =>
              changeMode("simulation")
            }
          >
            SIMULATION
          </button>

          <button
            className={
              selectedMode === "camera"
                ? "mode-button active"
                : "mode-button"
            }
            onClick={() =>
              changeMode("camera")
            }
          >
            CAMERA
          </button>

        </div>

      </section>


      {/* =====================================================
          LIVE TRAFFIC
          ===================================================== */}
      {/* =====================================================
    LIVE CAMERA
    ===================================================== */}

{selectedMode === "camera" && (
  <section>

    <div className="section-title">

      <h2>
        Live Camera + YOLO
      </h2>

      <span>
        Vehicle Detection
      </span>

    </div>

    <div className="camera-card">

      <img
        src="http://127.0.0.1:8000/camera/feed"
        alt="Live YOLO traffic detection"
        className="camera-feed"
      />

    </div>

  </section>
)}

      <section>

        <div className="section-title">

          <h2>
            Live Traffic
          </h2>

          <span>
            {selectedMode === "camera"
              ? "YOLO Camera"
              : "SUMO Simulation"}
          </span>

        </div>


        <div className="traffic-grid">

          <TrafficCard
            name="NORTH"
            value={traffic.north}
          />

          <TrafficCard
            name="SOUTH"
            value={traffic.south}
          />

          <TrafficCard
            name="EAST"
            value={traffic.east}
          />

          <TrafficCard
            name="WEST"
            value={traffic.west}
          />

        </div>

      </section>


      {/* =====================================================
          SIGNAL CONTROL
          ===================================================== */}

      <section>

        <div className="section-title">

          <h2>
            Adaptive Signal Control
          </h2>

          <span>
            Real-Time Decision
          </span>

        </div>


        <div className="control-grid">

          <div className="control-card">

            <div className="signal-row">

              <span>
                North-South Demand
              </span>

              <strong>
                {traffic.ns_traffic}
              </strong>

            </div>


            <div className="signal-row">

              <span>
                East-West Demand
              </span>

              <strong>
                {traffic.ew_traffic}
              </strong>

            </div>


            <div className="signal-row">

              <span>
                Current Phase
              </span>

              <strong>
                {traffic.phase}
              </strong>

            </div>

          </div>


          <div className="priority-card">

            <span className="small-label">
              CURRENT SIGNAL PRIORITY
            </span>

            <h3>
              {traffic.priority}
            </h3>

            <div className="green-time">

              {Number(
                traffic.green_time
              ).toFixed(1)}

              <span>
                sec
              </span>

            </div>

            <span className="small-label">
              PHASE TIME
            </span>

          </div>

        </div>

      </section>


      {/* =====================================================
          PERFORMANCE BENCHMARK
          ===================================================== */}

      <section>

        <div className="section-title">

          <h2>
            Performance Benchmark
          </h2>

          <span>
            Fixed-Time vs Adaptive
          </span>

        </div>


        <div className="scenario-selector">

          <label htmlFor="scenario">
            Scenario
          </label>

          <select
            id="scenario"
            value={selectedScenario}
            onChange={(event) =>
              setSelectedScenario(
                event.target.value
              )
            }
          >

            <option value="Balanced">
              Balanced
            </option>

            <option value="NS_Heavy">
              North-South Heavy
            </option>

            <option value="EW_Heavy">
              East-West Heavy
            </option>

          </select>

        </div>


        <div className="benchmark-card">

          <table>

            <thead>

              <tr>

                <th>
                  Metric
                </th>

                <th>
                  Fixed-Time
                </th>

                <th>
                  Adaptive
                </th>

                <th>
                  Improvement
                </th>

              </tr>

            </thead>


            <tbody>

              <tr>

                <td>
                  Waiting Time
                </td>

                <td>
                  {
                    selectedResults.fixed_waiting.toFixed(
                      2
                    )
                  }{" "}
                  s
                </td>

                <td className="better">
                  {
                    selectedResults.adaptive_waiting.toFixed(
                      2
                    )
                  }{" "}
                  s
                </td>

                <td className="better">
                  {waitingImprovement}% ↓
                </td>

              </tr>


              <tr>

                <td>
                  Queue Length
                </td>

                <td>
                  {
                    selectedResults.fixed_queue.toFixed(
                      2
                    )
                  }
                </td>

                <td className="better">
                  {
                    selectedResults.adaptive_queue.toFixed(
                      2
                    )
                  }
                </td>

                <td className="better">
                  {queueImprovement}% ↓
                </td>

              </tr>


              <tr>

                <td>
                  Throughput
                </td>

                <td>
                  {
                    selectedResults.fixed_throughput
                  }
                </td>

                <td className="better">
                  {
                    selectedResults.adaptive_throughput
                  }
                </td>

                <td className="better">
                  {throughputImprovement}% ↑
                </td>

              </tr>

            </tbody>

          </table>

        </div>

      </section>


      {/* =====================================================
          CONTROL PIPELINE
          ===================================================== */}

      <section>

        <div className="section-title">

          <h2>
            Control Pipeline
          </h2>

          <span>
            ATLAS Architecture
          </span>

        </div>


        <div className="pipeline">

          <PipelineStep
            number="01"
            title="Traffic State"
            text="N / S / E / W"
          />

          <div className="arrow">
            →
          </div>

          <PipelineStep
            number="02"
            title="Controller"
            text="Adaptive Decision"
          />

          <div className="arrow">
            →
          </div>

          <PipelineStep
            number="03"
            title="Signal"
            text="Dynamic Green"
          />

          <div className="arrow">
            →
          </div>

          <PipelineStep
            number="04"
            title="SUMO"
            text="Simulation"
          />

        </div>

      </section>


      <footer>
        ATLAS Traffic Optimizer · PS31
      </footer>

    </div>
  );
}


/* ============================================================
   TRAFFIC CARD
   ============================================================ */

function TrafficCard({ name, value }) {

  return (
    <div className="traffic-card">

      <span className="direction">
        {name}
      </span>

      <div className="vehicle-count">
        {value}
      </div>

      <span className="vehicle-label">
        vehicles
      </span>

    </div>
  );
}


/* ============================================================
   PIPELINE STEP
   ============================================================ */

function PipelineStep({
  number,
  title,
  text
}) {

  return (
    <div className="pipeline-step">

      <span className="pipeline-number">
        {number}
      </span>

      <strong>
        {title}
      </strong>

      <span>
        {text}
      </span>

    </div>
  );
}


export default App;