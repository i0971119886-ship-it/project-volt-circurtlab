import json
from pathlib import Path
from validation_engine import ValidationEngine

definition = json.loads(
    Path("circuits/test/divider_validation.json")
    .read_text()
)

engine = ValidationEngine(definition)

root = Path("simulation/results/repair_test")

expected = {
    "healthy": True,
    "open": False,
    "short": False,
    "drift": False,
    "repaired": True
}

count = 0

for state, target in expected.items():

    folder = root / state

    result = json.loads(
        (folder / "result.json").read_text()
    )

    report = engine.evaluate(result)

    (folder / "validation.json").write_text(
        json.dumps(report, indent=2)
    )

    actual = report["repair_success"]

    assert actual == target, state

    count += 1

    print(
        "[PASS]",
        state,
        "->",
        "ACCEPTED" if actual else "REJECTED"
    )

print("-" * 50)
print(f"VALIDATION TESTS: {count}/5")
print("REPAIR VALIDATION ENGINE READY")
