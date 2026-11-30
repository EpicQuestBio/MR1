> **Navigation:** [MR1 Root](../README.md) / simulations

# Multiphysics, SPICE & FEA Simulations

Comprehensive scientific and physics simulations for MR1: single-molecule translocation electrokinetics, fluid dynamics, op-amp SPICE modeling, living hinge FEA, guard-ring electrostatics, and topology optimization.

## Subdirectories & Navigation

- **Parent Directory:** [.. (Root)](../README.md)
- **Child Subdirectories:**
  - [spice_models/](spice_models/README.md)

## Related Subsystems & Cross-References

- [MR1 Root](../README.md)
- [SPICE Models](spice_models/README.md)
- [Amplifier](../Amplifier/README.md)
- [CAD Models](../src/README.md)
- [Specs](../docs/README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [amplifier_circuit_simulation.py](amplifier_circuit_simulation.py) | Python Script / Module | SPICE circuit simulation verifying Route 1 and Route 2 frequency response, noise floor, and gain. |
| [em_board_analysis.py](em_board_analysis.py) | Python Script / Module | Electromagnetic board analysis script evaluating track parasitics and ground return paths. |
| [flexure_living_hinge_fea.py](flexure_living_hinge_fea.py) | Python Script / Module | Finite element analysis (FEA) of torque cap compliant PETG flexures and living hinges. |
| [fluidic_dynamics_nanopore.py](fluidic_dynamics_nanopore.py) | Python Script / Module | Computational fluid dynamics simulation of flow velocity, pressure drops, and shear in chambers. |
| [four_electrode_cell_simulation.py](four_electrode_cell_simulation.py) | Python Script / Module | Electrokinetic simulation of 4-electrode cell potential distribution and driven guard isolation. |
| [gcode_toolpath_fea.py](gcode_toolpath_fea.py) | Python Script / Module | Toolpath and 3D printing thermal stress analysis for machined Delrin and printed parts. |
| [guard_ring_electrostatics.py](guard_ring_electrostatics.py) | Python Script / Module | Electrostatic field solver calculating leakage current suppression by active guard rings. |
| [kicad_spice_validator.py](kicad_spice_validator.py) | Python Script / Module | Direct netlist extraction and ngspice validation utility for KiCad schematics. |
| [micropore_configuration_table.py](micropore_configuration_table.py) | Python Script / Module | Parametric calculation table for micropore apertures across varied salt concentrations. |
| [nanopore_electrokinetics.py](nanopore_electrokinetics.py) | Python Script / Module | Poisson-Nernst-Planck simulation of ionic current and single-molecule translocation blockades. |
| [opamp_signal_conditioning.py](opamp_signal_conditioning.py) | Python Script / Module | Simulation of anti-aliasing filters, pole placements, and phase margin for analog stages. |
| [pore_dac_dynamics.py](pore_dac_dynamics.py) | Python Script / Module | Dynamic simulation of DAC settling time, transmembrane step response, and voltage clamping. |
| [torque_cap_topology_optimization.py](torque_cap_topology_optimization.py) | Python Script / Module | Topology optimization script optimizing stiffness-to-weight ratio of the torque limiter cap. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
