from copy import deepcopy


class FaultEngine:

    def __init__(self, circuit):

        self.original = deepcopy(circuit)
        self.active_faults = {}

    def inject(self, component_id, fault_type,
               value=None):

        component = next(
            c for c in self.original["components"]
            if c["id"] == component_id
        )

        if component["type"] != "resistor":
            raise ValueError(
                "Only resistor faults supported"
            )

        if fault_type == "open":
            resistance = 1e12

        elif fault_type == "short":
            resistance = 1e-6

        elif fault_type == "parameter_drift":
            if value is None or value <= 0:
                raise ValueError("Invalid resistance")
            resistance = value

        else:
            raise ValueError("Unknown fault")

        self.active_faults[component_id] = {
            "fault_type": fault_type,
            "parameter_overrides": {
                "resistance_ohm": resistance
            }
        }

    def repair(self, component_id):

        self.active_faults.pop(
            component_id, None
        )

    def get_circuit(self):

        circuit = deepcopy(self.original)

        for component in circuit["components"]:

            cid = component["id"]

            if cid in self.active_faults:

                fault = self.active_faults[cid]

                component["parameters"].update(
                    fault["parameter_overrides"]
                )

        return circuit
