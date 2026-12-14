# Architecture

`dynamic_simulator.py` is the simulation implementation. `run_dynamic_simulation(number_of_devices=3, number_of_servers=3, number_of_tasks=50)` seeds Python's `random` module, creates devices, edge servers, network connections and arrival-sorted tasks, processes each task, prints summaries, and returns the in-memory objects.

`Device` and `Task` hold workload/device state. `DynamicEdgeServer` models parallel CPU slots using availability timestamps. `build_options` estimates local/edge candidate timing, energy, load and deadline feasibility. `amito_dynamic_decision` scores feasible options. `run_dynamic_simulation` applies the selected local execution or edge scheduling, or records rejection if no option is feasible.

The demo is deliberately separate from the simulator's main guard: invoking `run_demo.py` calls the function with a small bounded configuration. Importing the module does not trigger its default run because the simulator has a main guard.

The returned `tasks` list includes both completed and rejected task objects. The two terminal collections contain references to those same objects. This project does not serialize them.
