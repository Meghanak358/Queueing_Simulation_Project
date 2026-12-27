# Queueing Theory Simulation Dashboard

A beginner-friendly Python + Streamlit project for running repeated queueing simulations and comparing server configurations.

## What does "scenario" mean here?

One scenario is one independent simulation replication with a different random seed. Each replication simulates the selected number of customers under the same arrival rate, service rate, and server count.

Example: selecting 500 scenarios and 200 customers means 500 independent experiments, each containing 200 simulated customers.

## Requirements

- Python 3.9 or newer
- VS Code (or another editor)
- Internet connection for the first package installation

## Run in VS Code

1. Unzip the project.
2. Open the extracted `Queueing_Simulation_Project` folder in VS Code.
3. Open Terminal → New Terminal.
4. (Recommended) Create a virtual environment:

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Start the dashboard:

   ```bash
   python -m streamlit run app.py
   ```

7. A browser tab should open automatically, usually at `http://localhost:8501`.

## Dashboard controls

- Number of scenarios: 10, 50, 100, or 500
- Customers per scenario
- Arrival rate (customers/hour)
- Service rate per server (customers/hour)
- Number of servers
- Random seed
- Server cost and waiting cost for the optimization comparison

Click **Run simulation** after changing inputs.

## Important model notes

This project uses an M/M/c queue assumption:
- arrivals follow a Poisson process (exponentially distributed inter-arrival times)
- service times are exponentially distributed
- one shared queue feeds multiple identical servers
- the system is stable only when arrival rate < total service capacity (`lambda < c * mu`)

The "best" scenario is the run with the lowest average waiting time; the "worst" has the highest. The optimization recommendation is different: it is the server count with the lowest weighted objective score (waiting cost + server operating cost). These are illustrative cost assumptions and should be explained/adjusted for your assignment.

## Troubleshooting

- If `python` is not recognized on Windows, try `py` instead.
- If Streamlit is not found, activate the virtual environment and run:
  `python -m pip install -r requirements.txt`
- To stop the app, click the terminal and press `Ctrl+C`.

## Suggested project extensions

- Add confidence intervals across replications.
- Compare FIFO with priority queues.
- Add multiple customer classes.
- Export optimization results separately.
- Use real input distributions if your professor supplies data.
