import json
import math
from pathlib import Path
from jsonschema import validate

ROOT = Path(__file__).resolve().parents[1]


class ValidationEngine:

    def __init__(self, definition):

        schema = json.loads(
            (ROOT / "schemas/validation.schema.json")
            .read_text()
        )

        validate(definition, schema)

        self.definition = definition

    def measure(self, result, check):

        kind = check["measurement"]
        target = check["target"]

        if kind == "voltage_dc":

            nodes = result["node_voltages"]
            reference = check.get("reference", "0")

            return nodes[target] - nodes[reference]

        fields = {
            "current_dc": "current_a",
            "resistance": "resistance_ohm",
            "power": "power_w"
        }

        if kind in fields:
            return result["components"][target][
                fields[kind]
            ]

        raise ValueError(
            f"Unsupported measurement: {kind}"
        )

    def evaluate(self, result):

        if result["status"] != "success":
            raise ValueError("Simulation failed")

        if result["circuit_id"] != \
                self.definition["circuit_id"]:
            raise ValueError("Circuit ID mismatch")

        checks = []

        for check in self.definition["checks"]:

            required = check.get("required", True)

            lower = check.get("min", -math.inf)
            upper = check.get("max", math.inf)

            if lower > upper:
                raise ValueError("Invalid limits")

            try:
                value = self.measure(result, check)

                passed = (
                    math.isfinite(value)
                    and lower <= value <= upper
                )

                error = None

            except (KeyError, ValueError, TypeError) as e:

                value = None
                passed = False
                error = str(e)

            checks.append({
                "check_id": check["check_id"],
                "target": check["target"],
                "measurement": check["measurement"],
                "value": value,
                "unit": check["unit"],
                "min": check.get("min"),
                "max": check.get("max"),
                "required": required,
                "passed": passed,
                "error": error
            })

        required_checks = [
            c for c in checks if c["required"]
        ]

        passed = bool(required_checks) and all(
            c["passed"] for c in required_checks
        )

        return {
            "validation_id":
                self.definition["validation_id"],
            "circuit_id": result["circuit_id"],
            "repair_success": passed,
            "checks": checks
        }
