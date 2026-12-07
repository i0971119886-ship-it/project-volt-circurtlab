import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def validate_circuit(circuit):
    schema_path = ROOT / "schemas/circuit.schema.json"
    schema = json.loads(
        schema_path.read_text(encoding="utf-8")
    )

    Draft202012Validator(schema).validate(circuit)

    nodes = set(circuit["nodes"])
    component_ids = set()

    for component in circuit["components"]:
        cid = component["id"]

        if cid in component_ids:
            raise ValueError(
                f"Duplicate component ID: {cid}"
            )

        component_ids.add(cid)

        for pin, node in component["pins"].items():
            if node not in nodes:
                raise ValueError(
                    f"{cid}.{pin}: Unknown node {node}"
                )

    return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python generators/circuit_validator.py FILE"
        )

    path = Path(sys.argv[1])
    circuit = json.loads(
        path.read_text(encoding="utf-8")
    )

    validate_circuit(circuit)

    print("Circuit ID:", circuit["circuit_id"])
    print("Components:", len(circuit["components"]))
    print("Nodes:", len(circuit["nodes"]))
    print("VALIDATION PASSED")
