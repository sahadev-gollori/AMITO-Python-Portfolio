import random


# ============================================================
# DEVICE
# ============================================================

class Device:

    def __init__(
        self,
        device_id,
        cpu_speed,
        battery_level,
        cpu_power,
        transmission_power
    ):
        self.device_id = device_id
        self.cpu_speed = cpu_speed
        self.battery_level = battery_level
        self.cpu_power = cpu_power
        self.transmission_power = transmission_power

    def __repr__(self):
        return self.device_id


# ============================================================
# TASK
# ============================================================

class Task:

    def __init__(
        self,
        task_id,
        device_id,
        arrival_time,
        data_size,
        cpu_cycles,
        deadline
    ):
        self.task_id = task_id
        self.device_id = device_id
        self.arrival_time = arrival_time
        self.data_size = data_size
        self.cpu_cycles = cpu_cycles
        self.deadline = deadline

        self.decision = None

        self.start_time = None
        self.completion_time = None

        self.actual_latency = None
        self.actual_energy = None

        self.queue_delay = 0.0
        self.transmission_time = 0.0
        self.execution_time = 0.0


# ============================================================
# NETWORK CONNECTION
# ============================================================

class NetworkConnection:

    def __init__(
        self,
        device_id,
        server_id,
        bandwidth,
        latency
    ):
        self.device_id = device_id
        self.server_id = server_id

        self.bandwidth = bandwidth
        self.latency = latency


# ============================================================
# SERVER TASK
# ============================================================

class ServerTask:

    def __init__(
        self,
        task,
        slot_id,
        start_time,
        completion_time
    ):
        self.task = task
        self.slot_id = slot_id

        self.start_time = start_time
        self.completion_time = completion_time


# ============================================================
# DYNAMIC EDGE SERVER
# ============================================================

class DynamicEdgeServer:

    def __init__(
        self,
        server_id,
        cpu_capacity,
        cpu_slots=4
    ):
        self.server_id = server_id

        self.cpu_capacity = cpu_capacity

        # Number of parallel CPU execution slots.
        self.cpu_slots = cpu_slots

        # Each slot stores the time when it becomes free.
        #
        # Example:
        #
        # [10.2, 7.4, 5.1, 12.8]
        #
        # means:
        # Slot 1 becomes free at 10.2s
        # Slot 2 becomes free at 7.4s
        # Slot 3 becomes free at 5.1s
        # Slot 4 becomes free at 12.8s
        self.slot_available_times = [
            0.0
            for _ in range(cpu_slots)
        ]

        # Tasks currently assigned to the server.
        self.scheduled_tasks = []


    # --------------------------------------------------------
    # Update server
    # --------------------------------------------------------

    def update(self, current_time):

        remaining_tasks = []

        for server_task in self.scheduled_tasks:

            if (
                server_task.completion_time
                > current_time
            ):
                remaining_tasks.append(
                    server_task
                )

        self.scheduled_tasks = remaining_tasks


    # --------------------------------------------------------
    # Number of currently busy CPU slots
    # --------------------------------------------------------

    def busy_slots(self, current_time):

        busy = 0

        for available_time in self.slot_available_times:

            if available_time > current_time:

                busy += 1

        return busy


    # --------------------------------------------------------
    # Current CPU load
    # --------------------------------------------------------

    def cpu_load(self, current_time):

        busy = self.busy_slots(
            current_time
        )

        return busy / self.cpu_slots


    # --------------------------------------------------------
    # Queue length
    # --------------------------------------------------------

    def queue_length(self, current_time):

        queue = 0

        for available_time in self.slot_available_times:

            if available_time > current_time:

                queue += 1

        return max(
            0,
            queue - 1
        )


    # --------------------------------------------------------
    # Find earliest available CPU slot
    # --------------------------------------------------------

    def earliest_slot(self):

        earliest_time = min(
            self.slot_available_times
        )

        slot_id = self.slot_available_times.index(
            earliest_time
        )

        return slot_id, earliest_time


    # --------------------------------------------------------
    # Schedule task
    # --------------------------------------------------------

    def schedule_task(
        self,
        task,
        ready_time
    ):

        slot_id, available_time = (
            self.earliest_slot()
        )

        start_time = max(
            ready_time,
            available_time
        )

        execution_time = (
            task.cpu_cycles
            / self.cpu_capacity
        )

        completion_time = (
            start_time
            + execution_time
        )

        # Reserve this CPU slot.
        self.slot_available_times[
            slot_id
        ] = completion_time

        server_task = ServerTask(
            task,
            slot_id,
            start_time,
            completion_time
        )

        self.scheduled_tasks.append(
            server_task
        )

        return server_task


# ============================================================
# NETWORK UPDATE
# ============================================================

def update_network(connection):

    connection.bandwidth += random.uniform(
        -2.0,
        2.0
    )

    connection.latency += random.uniform(
        -0.01,
        0.01
    )

    connection.bandwidth = max(
        3.0,
        min(
            connection.bandwidth,
            25.0
        )
    )

    connection.latency = max(
        0.01,
        min(
            connection.latency,
            0.15
        )
    )


# ============================================================
# FIND CONNECTION
# ============================================================

def find_connection(
    device_id,
    server_id,
    connections
):

    for connection in connections:

        if (
            connection.device_id == device_id
            and connection.server_id == server_id
        ):
            return connection

    return None


# ============================================================
# GET SERVER QUEUE DELAY
# ============================================================

def estimate_queue_delay(
    server,
    ready_time
):

    _, earliest_available = (
        server.earliest_slot()
    )

    return max(
        0.0,
        earliest_available - ready_time
    )


# ============================================================
# EDGE EXECUTION TIME
# ============================================================

def estimate_edge_execution(
    task,
    server
):

    return (
        task.cpu_cycles
        / server.cpu_capacity
    )


# ============================================================
# BUILD OPTIONS
# ============================================================

def build_options(
    device,
    task,
    servers,
    connections,
    current_time
):

    options = []


    # ========================================================
    # LOCAL
    # ========================================================

    local_time = (
        task.cpu_cycles
        / device.cpu_speed
    )

    local_energy = (
        device.cpu_power
        * local_time
    )

    options.append(
        {
            "name": "LOCAL",
            "type": "LOCAL",
            "time": local_time,
            "energy": local_energy,
            "load": 0.0,
            "queue": 0,
            "feasible": (
                local_time <= task.deadline
            )
        }
    )


    # ========================================================
    # EDGE SERVERS
    # ========================================================

    for server in servers:

        server.update(
            current_time
        )

        connection = find_connection(
            device.device_id,
            server.server_id,
            connections
        )

        if connection is None:
            continue


        # ----------------------------------------------------
        # Transmission
        # ----------------------------------------------------

        transmission_time = (
            task.data_size
            / connection.bandwidth
        )


        transmission_energy = (
            device.transmission_power
            * transmission_time
        )


        # Task becomes ready at server after transmission.
        ready_time = (
            current_time
            + connection.latency
            + transmission_time
        )


        # ----------------------------------------------------
        # Queue
        # ----------------------------------------------------

        queue_delay = (
            estimate_queue_delay(
                server,
                ready_time
            )
        )


        # ----------------------------------------------------
        # CPU execution
        # ----------------------------------------------------

        execution_time = (
            estimate_edge_execution(
                task,
                server
            )
        )


        # ----------------------------------------------------
        # Total predicted latency
        # ----------------------------------------------------

        total_time = (
            connection.latency
            + transmission_time
            + queue_delay
            + execution_time
        )


        load = (
            server.cpu_load(
                current_time
            )
            * 100
        )


        queue = server.queue_length(
            current_time
        )


        options.append(
            {
                "name": server.server_id,
                "type": "EDGE",

                "time": total_time,

                "energy": transmission_energy,

                "load": load,

                "queue": queue,

                "feasible": (
                    total_time <= task.deadline
                )
            }
        )


    return options


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_lower(
    value,
    minimum,
    maximum
):

    if maximum == minimum:

        return 0.0

    return (
        (value - minimum)
        / (maximum - minimum)
    )


# ============================================================
# ADAPTIVE WEIGHTS
# ============================================================

def calculate_adaptive_weights(
    device,
    task,
    feasible_options
):

    fastest_time = min(
        option["time"]
        for option in feasible_options
    )


    time_priority = min(
        1.0,
        fastest_time / task.deadline
    )


    energy_priority = (
        1
        - device.battery_level / 100
    )


    edge_options = [
        option
        for option in feasible_options
        if option["type"] == "EDGE"
    ]


    if edge_options:

        average_load = (
            sum(
                option["load"]
                for option in edge_options
            )
            / len(edge_options)
        )

        load_priority = (
            average_load / 100
        )

    else:

        load_priority = 0.0


    priority_sum = (
        time_priority
        + energy_priority
        + load_priority
    )


    if priority_sum == 0:

        return (
            1 / 3,
            1 / 3,
            1 / 3
        )


    time_weight = (
        time_priority
        / priority_sum
    )

    energy_weight = (
        energy_priority
        / priority_sum
    )

    load_weight = (
        load_priority
        / priority_sum
    )


    return (
        time_weight,
        energy_weight,
        load_weight
    )


# ============================================================
# CALCULATE SCORES
# ============================================================

def calculate_scores(
    feasible_options,
    time_weight,
    energy_weight,
    load_weight
):

    times = [
        option["time"]
        for option in feasible_options
    ]

    energies = [
        option["energy"]
        for option in feasible_options
    ]


    min_time = min(times)
    max_time = max(times)

    min_energy = min(energies)
    max_energy = max(energies)


    edge_options = [
        option
        for option in feasible_options
        if option["type"] == "EDGE"
    ]


    if edge_options:

        loads = [
            option["load"]
            for option in edge_options
        ]

        min_load = min(loads)
        max_load = max(loads)

    else:

        min_load = 0
        max_load = 0


    for option in feasible_options:

        norm_time = normalize_lower(
            option["time"],
            min_time,
            max_time
        )


        norm_energy = normalize_lower(
            option["energy"],
            min_energy,
            max_energy
        )


        if option["type"] == "EDGE":

            norm_load = normalize_lower(
                option["load"],
                min_load,
                max_load
            )


            score = (
                time_weight
                * norm_time

                + energy_weight
                * norm_energy

                + load_weight
                * norm_load
            )


        else:

            total_weight = (
                time_weight
                + energy_weight
            )


            if total_weight == 0:

                score = 0.0

            else:

                local_time_weight = (
                    time_weight
                    / total_weight
                )

                local_energy_weight = (
                    energy_weight
                    / total_weight
                )


                score = (
                    local_time_weight
                    * norm_time

                    + local_energy_weight
                    * norm_energy
                )


        option["score"] = score


    return feasible_options


# ============================================================
# AMITO DECISION
# ============================================================

def amito_dynamic_decision(
    device,
    task,
    servers,
    connections,
    current_time
):

    options = build_options(
        device,
        task,
        servers,
        connections,
        current_time
    )


    feasible_options = [
        option
        for option in options
        if option["feasible"]
    ]


    if not feasible_options:

        return None


    (
        time_weight,
        energy_weight,
        load_weight
    ) = calculate_adaptive_weights(
        device,
        task,
        feasible_options
    )


    feasible_options = calculate_scores(
        feasible_options,
        time_weight,
        energy_weight,
        load_weight
    )


    best_option = min(
        feasible_options,
        key=lambda option: option["score"]
    )


    return {
        "options": options,

        "feasible_options":
            feasible_options,

        "time_weight":
            time_weight,

        "energy_weight":
            energy_weight,

        "load_weight":
            load_weight,

        "best_option":
            best_option
    }


# ============================================================
# GENERATE DEVICES
# ============================================================

def generate_devices(
    number_of_devices
):

    devices = []

    for i in range(
        number_of_devices
    ):

        devices.append(
            Device(

                device_id=f"D{i + 1}",

                # CHANGED RANGE
                cpu_speed=random.uniform(
                    1.0,
                    6.0
                ),

                # CHANGED RANGE
                battery_level=random.uniform(
                    5.0,
                    100.0
                ),

                # CHANGED RANGE
                cpu_power=random.uniform(
                    0.8,
                    5.0
                ),

                transmission_power=random.uniform(
                    0.5,
                    2.0
                )
            )
        )

    return devices


# ============================================================
# GENERATE SERVERS
# ============================================================

def generate_servers(
    number_of_servers
):

    servers = []

    for i in range(
        number_of_servers
    ):

        cpu_capacity = random.uniform(
            4.0,
            12.0
        )

        servers.append(
            DynamicEdgeServer(
                server_id=f"S{i + 1}",
                cpu_capacity=cpu_capacity,
                cpu_slots=4
            )
        )

    return servers


# ============================================================
# GENERATE CONNECTIONS
# ============================================================

def generate_connections(
    devices,
    servers
):

    connections = []

    for device in devices:

        for server in servers:

            connections.append(
                NetworkConnection(

                    device.device_id,

                    server.server_id,

                    # CHANGED RANGE
                    random.uniform(
                        3.0,
                        25.0
                    ),

                    # CHANGED RANGE
                    random.uniform(
                        0.01,
                        0.15
                    )
                )
            )

    return connections


# ============================================================
# GENERATE TASKS
# ============================================================

def generate_tasks(
    devices,
    number_of_tasks
):

    tasks = []

    for i in range(
        number_of_tasks
    ):

        device = random.choice(
            devices
        )


        arrival_time = random.uniform(
            0,
            number_of_tasks * 0.5
        )


        tasks.append(
            Task(

                task_id=f"T{i + 1}",

                device_id=device.device_id,

                arrival_time=arrival_time,

                # CHANGED RANGE
                data_size=random.uniform(
                    2.0,
                    60.0
                ),

                # CHANGED RANGE
                cpu_cycles=random.uniform(
                    1.0,
                    15.0
                ),

                # CHANGED RANGE
                deadline=random.uniform(
                    2.0,
                    15.0
                )
            )
        )


    tasks.sort(
        key=lambda task:
        task.arrival_time
    )


    return tasks


# ============================================================
# GET DEVICE
# ============================================================

def get_device(
    device_id,
    devices
):

    for device in devices:

        if device.device_id == device_id:

            return device

    return None


# ============================================================
# RUN DYNAMIC SIMULATION
# ============================================================

def run_dynamic_simulation(
    number_of_devices=3,
    number_of_servers=3,
    number_of_tasks=50
):

    random.seed(42)


    devices = generate_devices(
        number_of_devices
    )

    servers = generate_servers(
        number_of_servers
    )

    connections = generate_connections(
        devices,
        servers
    )

    tasks = generate_tasks(
        devices,
        number_of_tasks
    )


    completed_tasks = []

    rejected_tasks = []

    decision_counts = {
        "LOCAL": 0,
        "S1": 0,
        "S2": 0,
        "S3": 0,
        "REJECTED": 0
    }


    print()
    print("=" * 60)
    print("              DYNAMIC AMITO SIMULATION")
    print("=" * 60)

    print(
        f"Devices : {len(devices)}"
    )

    print(
        f"Servers : {len(servers)}"
    )

    print(
        f"Tasks   : {len(tasks)}"
    )

    print("=" * 60)
    print()


    # ========================================================
    # PROCESS TASKS
    # ========================================================

    for task in tasks:

        current_time = (
            task.arrival_time
        )


        # ----------------------------------------------------
        # Update server states
        # ----------------------------------------------------

        for server in servers:

            server.update(
                current_time
            )


        # ----------------------------------------------------
        # Update network conditions
        # ----------------------------------------------------

        for connection in connections:

            update_network(
                connection
            )


        device = get_device(
            task.device_id,
            devices
        )


        # ----------------------------------------------------
        # AMITO decision
        # ----------------------------------------------------

        result = amito_dynamic_decision(
            device,
            task,
            servers,
            connections,
            current_time
        )


        if result is None:

            task.decision = "REJECTED"

            rejected_tasks.append(
                task
            )

            decision_counts["REJECTED"] += 1

            print(
                f"{task.task_id:>4} | "
                f"{task.device_id:>3} | "
                f"REJECTED"
            )

            continue


        best = result[
            "best_option"
        ]

        decision = best[
            "name"
        ]

        task.decision = decision

        decision_counts[decision] += 1


        # ====================================================
        # LOCAL EXECUTION
        # ====================================================

        if decision == "LOCAL":

            execution_time = (
                task.cpu_cycles
                / device.cpu_speed
            )

            task.start_time = (
                current_time
            )

            task.completion_time = (
                current_time
                + execution_time
            )

            task.actual_latency = (
                execution_time
            )

            task.actual_energy = (
                device.cpu_power
                * execution_time
            )

            task.execution_time = (
                execution_time
            )


        # ====================================================
        # EDGE EXECUTION
        # ====================================================

        else:

            server = next(
                server
                for server in servers
                if server.server_id == decision
            )


            connection = find_connection(
                device.device_id,
                server.server_id,
                connections
            )


            # ------------------------------------------------
            # Transmission
            # ------------------------------------------------

            transmission_time = (
                task.data_size
                / connection.bandwidth
            )

            transmission_energy = (
                device.transmission_power
                * transmission_time
            )


            task.transmission_time = (
                transmission_time
            )


            # ------------------------------------------------
            # Time when task reaches server
            # ------------------------------------------------

            ready_time = (
                current_time
                + connection.latency
                + transmission_time
            )


            # ------------------------------------------------
            # Queue delay
            # ------------------------------------------------

            queue_delay = (
                estimate_queue_delay(
                    server,
                    ready_time
                )
            )


            task.queue_delay = (
                queue_delay
            )


            # ------------------------------------------------
            # CPU execution
            # ------------------------------------------------

            execution_time = (
                estimate_edge_execution(
                    task,
                    server
                )
            )


            task.execution_time = (
                execution_time
            )


            # ------------------------------------------------
            # Actual schedule
            # ------------------------------------------------

            server_task = (
                server.schedule_task(
                    task,
                    ready_time
                )
            )


            task.start_time = (
                server_task.start_time
            )

            task.completion_time = (
                server_task.completion_time
            )


            task.actual_latency = (
                task.completion_time
                - current_time
            )


            task.actual_energy = (
                transmission_energy
            )


        completed_tasks.append(
            task
        )


        # ====================================================
        # CURRENT SERVER STATES
        # ====================================================

        server_states = []


        for server in servers:

            load = (
                server.cpu_load(
                    current_time
                )
                * 100
            )

            queue = (
                server.queue_length(
                    current_time
                )
            )


            server_states.append(
                f"{server.server_id}:"
                f"{load:.0f}%/"
                f"{queue}q"
            )


        print(
            f"{task.task_id:>4} | "
            f"{task.device_id:>3} | "
            f"arrival={current_time:>6.2f}s | "
            f"decision={decision:>6} | "
            f"latency={task.actual_latency:>6.2f}s | "
            f"energy={task.actual_energy:>6.2f}J | "
            + " ".join(server_states)
        )


    # ========================================================
    # FINAL METRICS
    # ========================================================

    print()
    print("=" * 60)
    print("                    FINAL RESULTS")
    print("=" * 60)


    if completed_tasks:

        average_latency = (
            sum(
                task.actual_latency
                for task in completed_tasks
            )
            / len(completed_tasks)
        )


        average_energy = (
            sum(
                task.actual_energy
                for task in completed_tasks
            )
            / len(completed_tasks)
        )


        deadline_violations = sum(
            1
            for task in completed_tasks
            if task.actual_latency
            > task.deadline
        )


        print(
            f"Completed tasks       : "
            f"{len(completed_tasks)}"
        )

        print(
            f"Rejected tasks        : "
            f"{len(rejected_tasks)}"
        )

        print(
            f"Average latency       : "
            f"{average_latency:.4f} s"
        )

        print(
            f"Average device energy : "
            f"{average_energy:.4f} J"
        )

        print(
            f"Deadline violations   : "
            f"{deadline_violations}"
        )


    # ========================================================
    # DECISION DISTRIBUTION
    # ========================================================

    print()
    print("=" * 60)
    print("                 DECISION DISTRIBUTION")
    print("=" * 60)

    for option, count in decision_counts.items():

        percentage = (
            count
            / len(tasks)
            * 100
        )

        print(
            f"{option:>8}: "
            f"{count:2d} tasks "
            f"({percentage:5.1f}%)"
        )


    # ========================================================
    # FINAL SERVER STATE
    # ========================================================

    print()
    print("=" * 60)
    print("                 FINAL SERVER STATES")
    print("=" * 60)


    final_time = max(
        task.arrival_time
        for task in tasks
    )


    for server in servers:

        server.update(
            final_time
        )

        load = (
            server.cpu_load(
                final_time
            )
            * 100
        )

        queue = (
            server.queue_length(
                final_time
            )
        )


        print(
            f"{server.server_id}: "
            f"load={load:.2f}% | "
            f"queue={queue}"
        )


    print("=" * 60)


    return {
        "devices": devices,
        "servers": servers,
        "connections": connections,
        "tasks": tasks,
        "completed_tasks": completed_tasks,
        "rejected_tasks": rejected_tasks
    }


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    run_dynamic_simulation(
        number_of_devices=3,
        number_of_servers=3,
        number_of_tasks=50
    )