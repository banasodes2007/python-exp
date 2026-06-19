import simpy
import random
import statistics

# Simulation parameters
RANDOM_SEED = 42
NUM_CUSTOMERS = 100
INTERARRIVAL_TIME = 5      # Average time between arrivals
SERVICE_TIME = 4           # Average service time

random.seed(RANDOM_SEED)

# Store waiting times
waiting_times = []


def customer(env, name, server):
    """Customer process."""
    arrival_time = env.now

    # Request the server
    with server.request() as request:
        yield request

        # Calculate waiting time
        wait = env.now - arrival_time
        waiting_times.append(wait)

        print(
            f"{name} arrived at {arrival_time:.2f}, "
            f"started service at {env.now:.2f}, "
            f"waited {wait:.2f}"
        )

        # Service time
        service_duration = random.expovariate(1.0 / SERVICE_TIME)
        yield env.timeout(service_duration)


def arrival_process(env, server):
    """Generate customers."""
    for i in range(NUM_CUSTOMERS):
        env.process(customer(env, f"Customer-{i+1}", server))

        # Time until next arrival
        interarrival = random.expovariate(1.0 / INTERARRIVAL_TIME)
        yield env.timeout(interarrival)


# Create environment
env = simpy.Environment()

# Single-server resource
server = simpy.Resource(env, capacity=1)

# Start arrival process
env.process(arrival_process(env, server))

# Run simulation
env.run()

# Analysis
print("\n--- Waiting Time Analysis ---")
print(f"Number of customers: {len(waiting_times)}")
print(f"Average waiting time: {statistics.mean(waiting_times):.2f}")
print(f"Maximum waiting time: {max(waiting_times):.2f}")
print(f"Minimum waiting time: {min(waiting_times):.2f}")
print(f"Median waiting time: {statistics.median(waiting_times):.2f}")

# Percentage of customers who waited
num_waited = sum(1 for w in waiting_times if w > 0)
print(f"Customers who waited: {num_waited} ({100*num_waited/len(waiting_times):.1f}%)")
