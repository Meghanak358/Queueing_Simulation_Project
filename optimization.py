import pandas as pd
from simulation import run_experiments


def compare_server_options(n_scenarios, n_customers, arrival_rate, service_rate,
                           max_servers, server_cost, wait_cost, base_seed=10000):
    """Compare server counts using a transparent weighted cost objective."""
    rows = []
    for servers in range(1, max_servers + 1):
        if arrival_rate >= servers * service_rate:
            # An overloaded queue is unstable; exclude it from feasible recommendations.
            continue
        df = run_experiments(
            n_scenarios=n_scenarios,
            n_customers=n_customers,
            arrival_rate=arrival_rate,
            service_rate=service_rate,
            n_servers=servers,
            base_seed=base_seed,
        )
        mean_wait = float(df["average_wait_min"].mean())
        # Convert mean waiting minutes to waiting hours before applying cost per waiting hour.
        waiting_cost = (mean_wait / 60.0) * wait_cost
        operating_cost = servers * server_cost
        rows.append({
            "servers": servers,
            "mean_wait_min": mean_wait,
            "waiting_cost_per_hour": waiting_cost,
            "server_cost_per_hour": operating_cost,
            "objective_score": waiting_cost + operating_cost,
        })
    return pd.DataFrame(rows)
