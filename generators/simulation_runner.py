import json
import re
import subprocess
from pathlib import Path

from netlist_generator import NetlistGenerator


def simulate(circuit, output_dir):

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    netlist = output / "circuit.cir"

    NetlistGenerator(circuit).generate(netlist)

    source = netlist.read_text().splitlines()

    source = [
        line for line in source
        if line.strip().lower() not in {
            ".op", ".end"
        }
    ]

    nodes = [
        n for n in circuit["nodes"]
        if n != "0"
    ]

    variables = {}

    control = [".control", "op"]

    for i, node in enumerate(nodes):

        key = f"pv_node_{i}"
        variables[key] = node

        control.append(
            f"let {key} = v({node})"
        )
        control.append(f"print {key}")

    control += ["quit", ".endc", ".end"]

    netlist.write_text(
        "\n".join(source + control) + "\n"
    )

    result = subprocess.run(
        ["ngspice", "-b", str(netlist.resolve())],
        capture_output=True,
        text=True,
        timeout=30
    )

    log = result.stdout + "\n" + result.stderr

    (output / "simulation.log").write_text(log)

    if result.returncode != 0:
        raise RuntimeError(log)

    voltages = {"0": 0.0}

    for key, node in variables.items():

        match = re.search(
            rf"(?im)^\s*{key}\s*=\s*"
            r"([-+0-9.eE]+)",
            log
        )

        if not match:
            raise RuntimeError(
                f"Missing voltage: {node}"
            )

        voltages[node] = float(match.group(1))

    measurements = {}

    for component in circuit["components"]:

        if component["type"] != "resistor":
            continue

        cid = component["id"]
        pins = component["pins"]

        resistance = component[
            "parameters"
        ]["resistance_ohm"]

        voltage = (
            voltages[pins["1"]]
            - voltages[pins["2"]]
        )

        current = voltage / resistance

        measurements[cid] = {
            "voltage_v": voltage,
            "current_a": current,
            "resistance_ohm": resistance,
            "power_w": voltage * current
        }

    data = {
        "circuit_id": circuit["circuit_id"],
        "status": "success",
        "analysis": "dc_operating_point",
        "node_voltages": voltages,
        "components": measurements
    }

    (output / "result.json").write_text(
        json.dumps(data, indent=2)
    )

    return data


if __name__ == "__main__":

    circuit = json.loads(
        Path("circuits/test/divider.json").read_text()
    )

    result = simulate(
        circuit,
        "simulation/results/divider_healthy"
    )

    print(json.dumps(result, indent=2))
