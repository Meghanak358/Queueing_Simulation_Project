import random
import simpy
import pandas as pd


def simulate_one(n_customers, arrival_rate, service_rate, n_servers, seed):
    """Run one M/M/c queue experiment. Rates are expressed per hour."""
    rng = random.Random(seed)
    env = simpy.Environment()
    resource = simpy.Resource(env, capacity=n_servers)
    records = []
    busy_server_time = 0.0
    last_departure = 0.0

    def customer(customer_id):
        nonlocal busy_server_time, last_departure
        arrival_time = env.now
        with resource.request() as request:
            yield request
            service_start = env.now
            wait = service_start - arrival_time
            service_duration = rng.expovariate(service_rate) * 60.0
            busy_server_time += service_duration
            yield env.timeout(service_duration)
            departure = env.now
            last_departure = max(last_departure, departure)
            records.append({
                "customer": customer_id,
                "arrival_min": arrival_time,
                "service_start_min": service_start,
                "departure_min": departure,
                "waiting_min": wait,
                "service_min": service_duration,
                "system_time_min": departure - arrival_time,
            })

    def arrival_process():
        for i in range(n_customers):
            # Generate inter-arrival times in the process so customers arrive independently.
            if i > 0:
                yield env.timeout(rng.expovariate(arrival_rate) * 60.0)
            env.process(customer(i + 1))

    env.process(arrival_process())
    env.run()

    customer_df = pd.DataFrame(records).sort_values("customer")
    total_elapsed = max(last_departure, 1e-9)
    mean_wait = float(customer_df["waiting_min"].mean())
    utilization = min(100.0, (busy_server_time / (n_servers * total_elapsed)) * 100.0)
    throughput = n_customers / (total_elapsed / 60.0)
    # Approximate time-average queue length using Little's Law: Lq = lambda_effective * Wq.
    avg_queue = throughput * (mean_wait / 60.0)

    return {
        "average_wait_min": mean_wait,
        "maximum_wait_min": float(customer_df["waiting_min"].max()),
        "average_system_time_min": float(customer_df["system_time_min"].mean()),
        "average_queue_length": avg_queue,
        "utilization_pct": utilization,
        "throughput_per_hour": throughput,
    }


def run_experiments(n_scenarios, n_customers, arrival_rate, service_rate, n_servers, base_seed=42):
    rows = []
    for scenario in range(1, n_scenarios + 1):
        metrics = simulate_one(
            n_customers=n_customers,
            arrival_rate=arrival_rate,
            service_rate=service_rate,
            n_servers=n_servers,
            seed=base_seed + scenario,
        )
        rows.append({"scenario": scenario, **metrics})
    return pd.DataFrame(rows)
