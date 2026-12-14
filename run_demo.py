"""Run a small, reproducible AMITO dynamic simulation demonstration."""
import argparse

from dynamic_simulator import run_dynamic_simulation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=int, default=3)
    parser.add_argument("--devices", type=int, default=1)
    parser.add_argument("--servers", type=int, default=1)
    args = parser.parse_args()
    if min(args.tasks, args.devices, args.servers) < 1:
        parser.error("tasks, devices and servers must each be at least 1")
    result = run_dynamic_simulation(args.devices, args.servers, args.tasks)
    print("\nDemo result summary")
    print(f"Tasks returned: {len(result['tasks'])}")
    print(f"Completed: {len(result['completed_tasks'])}")
    print(f"Rejected: {len(result['rejected_tasks'])}")
    print("Results are in memory only; this demo does not write experiment files.")


if __name__ == "__main__":
    main()
