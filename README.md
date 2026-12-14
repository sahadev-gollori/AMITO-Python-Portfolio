# AMITO Python Dynamic Simulation

This repository contains a focused Python prototype for adaptive task offloading across local devices and edge servers. It is an independent simulator from the Java EdgeCloudSim AMITO release; no feature-parity claim is made.

## Run

Requires Python 3.10 or newer. The simulator and demo use only the Python standard library; there are no package dependencies.

```sh
python3 run_demo.py
python3 run_demo.py --tasks 3 --devices 1 --servers 1
```

The demo explicitly invokes `run_dynamic_simulation` with bounded defaults. The simulator prints task decisions and summary metrics, then returns devices, servers, connections, all tasks, completed tasks and rejected tasks in memory. It does not write result files.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

## How offloading works

Tasks are generated with device, arrival, workload and deadline attributes. At each task's arrival time, the simulator evaluates local execution and connected edge servers, filters options against the deadline, and selects the lowest-scoring feasible option using adaptive time, energy and load weights. Edge tasks are scheduled on the server's earliest available CPU slot. A task with no feasible option is marked `REJECTED`.

## Static and dynamic paths

The original static simulator creates candidate-decision dataset rows. Those rows describe evaluated options and are not task execution histories. This project focuses on the dynamic simulator, which models arrivals, server slots, execution start/completion, rejection, and simplified latency/energy values.

## Limitations and unfinished work

- This is a research prototype with simplified resource, network and energy models; outputs are simulated values, not physical measurements.
- Units for workload size, CPU cycles/capacity and bandwidth are not documented by the source.
- The random seed is reset to 42 inside each simulation call; the API does not currently expose a seed argument.
- The simulator prints aggregate results but has no structured result exporter in this project.
- Decision candidate scores, estimates and weights are not retained in returned task objects.
- VM/host identities, upload/download timestamps and explicit queue-entry/exit events are not modeled.
- The Python replay protocol and Visualizer integration are not implemented here.
- No license is included; ownership and third-party compatibility require review.

See [architecture](docs/architecture.md) and [limitations](docs/limitations.md).
