# Limitations

- Timing, workload, capacity and bandwidth input units are not specified in the source. Latency is printed in seconds and energy in joules, but these labels do not resolve every input unit.
- Energy is simplified: local tasks use device CPU power times execution duration; edge tasks use device transmission power times transmission duration. Server energy and idle power are not included.
- The model is not calibrated against physical equipment and should not be presented as physical measurement.
- Network values are perturbed during the run. Returned connection objects represent their final in-memory values, not a timestamped history.
- Queue delay is calculated from slot availability; queue-entry/exit events are not recorded.
- The decision function returns candidate options, weights and selected option, but the simulation's returned task objects retain only the decision string and execution fields.
- The seed is fixed internally to 42 rather than passed as run metadata.
- The static candidate dataset workflow is distinct and not included as a replay source.
- No Python replay exporter or Visualizer adapter is implemented in this portfolio candidate.
- Licensing and publication rights remain undecided pending ownership and compatibility review.
