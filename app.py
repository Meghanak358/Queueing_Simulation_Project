import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from simulation import run_experiments
from optimization import compare_server_options

st.set_page_config(page_title="QueueSim | Queueing Simulation", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {background: #f5f7ff; border: 1px solid #e5e9f5;
        padding: 14px 16px; border-radius: 14px;}
    div[data-testid="stSidebar"] {background: #f6f7fb;}
</style>
""", unsafe_allow_html=True)

st.title("QueueSim — Queueing Theory Simulation")
st.caption("Run repeatable queue simulations, compare scenarios, and explore server-capacity trade-offs.")

with st.sidebar:
    st.header("Simulation controls")
    scenario_count = st.selectbox("Number of scenarios", [10, 50, 100, 500], index=3)
    customers = st.number_input("Customers per scenario", min_value=20, max_value=5000, value=200, step=20)
    arrival_rate = st.number_input("Arrival rate (customers/hour)", min_value=0.1, max_value=500.0, value=10.0, step=0.5)
    service_rate = st.number_input("Service rate per server (customers/hour)", min_value=0.1, max_value=1000.0, value=15.0, step=0.5)
    servers = st.number_input("Number of servers", min_value=1, max_value=50, value=1, step=1)
    seed = st.number_input("Random seed", min_value=0, max_value=999999, value=42, step=1)
    st.divider()
    st.subheader("Optimization assumptions")
    server_cost = st.number_input("Cost per server (units/hour)", min_value=0.0, max_value=10000.0, value=10.0, step=1.0)
    wait_cost = st.number_input("Cost per waiting hour (units/customer)", min_value=0.0, max_value=10000.0, value=5.0, step=0.5)
    max_servers = st.number_input("Maximum servers to test", min_value=1, max_value=20, value=5, step=1)
    run = st.button("▶ Run simulation", type="primary", use_container_width=True)

if "results" not in st.session_state:
    st.session_state.results = None
    st.session_state.optimization = None
    st.session_state.settings = None

if run:
    if arrival_rate >= servers * service_rate:
        st.error("This configuration is unstable: arrival rate must be lower than total service capacity (servers × service rate). Increase servers/service rate or reduce arrival rate.")
    else:
        with st.spinner(f"Running {scenario_count} scenarios × {customers} customers..."):
            df = run_experiments(
                n_scenarios=int(scenario_count),
                n_customers=int(customers),
                arrival_rate=float(arrival_rate),
                service_rate=float(service_rate),
                n_servers=int(servers),
                base_seed=int(seed),
            )
            opt = compare_server_options(
                n_scenarios=min(int(scenario_count), 100),
                n_customers=int(customers),
                arrival_rate=float(arrival_rate),
                service_rate=float(service_rate),
                max_servers=int(max_servers),
                server_cost=float(server_cost),
                wait_cost=float(wait_cost),
                base_seed=int(seed) + 10000,
            )
        st.session_state.results = df
        st.session_state.optimization = opt
        st.session_state.settings = {
            "scenarios": scenario_count, "customers": customers,
            "arrival_rate": arrival_rate, "service_rate": service_rate,
            "servers": servers, "seed": seed
        }

df = st.session_state.results
opt = st.session_state.optimization

if df is None:
    st.info("Choose your inputs in the sidebar and click **Run simulation**. The dashboard will update with your results.")
    st.markdown("### What this dashboard measures")
    c1, c2, c3 = st.columns(3)
    c1.write("**Waiting time**\n\nTime from customer arrival until service begins.")
    c2.write("**Time in system**\n\nWaiting time plus service duration.")
    c3.write("**Utilization**\n\nEstimated proportion of server capacity being used.")
    st.stop()

avg_wait = df["average_wait_min"].mean()
best = df.loc[df["average_wait_min"].idxmin()]
worst = df.loc[df["average_wait_min"].idxmax()]
avg_util = df["utilization_pct"].mean()
avg_queue = df["average_queue_length"].mean()

st.markdown(f"**Current run:** {len(df):,} scenarios · {int(st.session_state.settings['customers']):,} customers per scenario · "
            f"{st.session_state.settings['servers']} server(s)")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Mean waiting time", f"{avg_wait:.2f} min")
m2.metric("Scenarios completed", f"{len(df):,}")
m3.metric("Mean server utilization", f"{avg_util:.1f}%")
m4.metric("Mean queue length", f"{avg_queue:.2f}")

st.divider()
left, right = st.columns([1.45, 1])
with left:
    st.subheader("Waiting time across scenarios")
    fig = px.line(df, x="scenario", y="average_wait_min", markers=True,
                  labels={"scenario": "Scenario", "average_wait_min": "Average wait (minutes)"})
    fig.update_layout(height=340, margin=dict(l=10,r=10,t=20,b=10), hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Best, typical and worst")
    a, b, c = st.columns(3)
    a.metric("Best", f"{best['average_wait_min']:.2f} min", f"Scenario {int(best['scenario'])}")
    b.metric("Overall mean", f"{avg_wait:.2f} min")
    c.metric("Worst", f"{worst['average_wait_min']:.2f} min", f"Scenario {int(worst['scenario'])}")
    hist = px.histogram(df, x="average_wait_min", nbins=20,
                        labels={"average_wait_min": "Average wait (minutes)"})
    hist.update_layout(height=245, margin=dict(l=10,r=10,t=10,b=10), yaxis_title="Scenario count")
    st.plotly_chart(hist, use_container_width=True)

st.divider()
st.subheader("Optimization: waiting-time and server-cost trade-off")
st.caption("The optimizer tests different server counts. It selects the lowest weighted objective: "
           "mean waiting cost + server operating cost. Change the cost assumptions in the sidebar.")
if opt is not None:
    best_opt = opt.loc[opt["objective_score"].idxmin()]
    x1, x2, x3 = st.columns(3)
    x1.metric("Suggested server count", f"{int(best_opt['servers'])}")
    x2.metric("Mean wait at suggestion", f"{best_opt['mean_wait_min']:.2f} min")
    x3.metric("Objective score", f"{best_opt['objective_score']:.2f}")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=opt["servers"], y=opt["mean_wait_min"], mode="lines+markers", name="Mean wait (min)"))
    fig2.update_layout(height=300, xaxis_title="Number of servers", yaxis_title="Mean waiting time (minutes)",
                       margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(opt.round(3), use_container_width=True, hide_index=True)

st.divider()
st.subheader("Scenario results")
show_cols = ["scenario", "average_wait_min", "maximum_wait_min", "average_system_time_min",
             "average_queue_length", "utilization_pct", "throughput_per_hour"]
st.dataframe(df[show_cols].round(3), use_container_width=True, hide_index=True)
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇ Download scenario results (CSV)", csv, "queueing_scenario_results.csv", "text/csv")

with st.expander("Model assumptions and interpretation"):
    st.markdown("""
    - This is a **single-queue, multiple-server** model (M/M/c): arrivals and service durations are exponentially distributed.
    - Each scenario is one independent simulation run using a different random seed.
    - Each run simulates the selected number of customers.
    - Waiting time is measured from arrival until service begins.
    - Utilization is estimated as total busy server-time divided by total available server-time.
    - The optimizer compares server counts from 1 to the selected maximum. Its result depends on the cost weights you enter.
    - Results are stochastic. Re-running with a different seed can change the best and worst scenario.
    """)
