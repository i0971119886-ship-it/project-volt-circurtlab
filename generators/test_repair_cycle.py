import json
from pathlib import Path

from fault_engine import FaultEngine
from simulation_runner import simulate

circuit = json.loads(
    Path("circuits/test/divider.json").read_text()
)

engine = FaultEngine(circuit)

results = []


def test(name, expected):

    result = simulate(
        engine.get_circuit(),
        f"simulation/results/repair_test/{name}"
    )

    voltage = result["node_voltages"]["VOUT"]

    passed = abs(voltage - expected) < 0.05

    results.append({
        "test": name,
        "voltage_v": voltage,
        "expected_v": expected,
        "passed": passed
    })

    print(
        f"[{'PASS' if passed else 'FAIL'}] "
        f"{name}: {voltage:.6f} V"
    )


test("healthy", 8.0)

engine.inject("R1", "open")
test("open", 0.0)

engine.inject("R1", "short")
test("short", 12.0)

engine.inject("R1", "parameter_drift", 4000)
test("drift", 4.0)

engine.repair("R1")
test("repaired", 8.0)

Path(
    "simulation/results/repair_test/summary.json"
).write_text(json.dumps(results, indent=2))

passed = sum(r["passed"] for r in results)

print("=" * 50)
print(f"REPAIR TESTS: {passed}/{len(results)}")

assert passed == len(results)

print("REPAIR CYCLE VERIFIED")
