# Tests

The suite in [tests/](../tests/) uses pytest.

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

It has 169 tests and takes about a minute. Most of that time goes into the full flights.

## Shared setup

[conftest.py](../tests/conftest.py) adds the repository root to the path and selects the matplotlib backend that draws without windows.

It defines `volar(**cambios)`, which simulates the Xitle II through the interface backend with LSODA and wind seed 1, changing only the parameters passed in. Two session fixtures, `vuelo_libre` and `vuelo_paracaidas`, hold a free flight and a parachute flight. They are simulated once and shared by every test that asks for them.

## Files

| File | What it checks |
| --- | --- |
| [test_atmosfera.py](../tests/test_atmosfera.py) | the atmosphere against tabulated standard values, the site altitude, the pressure levels of the flight day, and that a hot day gives thinner air |
| [test_integradores.py](../tests/test_integradores.py) | my integrators on projectile motion, their order of convergence, the Fehlberg coefficients and order conditions, and that the adaptive ones change their step |
| [test_metodos.py](../tests/test_metodos.py) | the catalog has nine methods with the right names, the simulator and the interface offer the same list, and `resolver` handles free step, maximum step, fixed step and events |
| [test_geografia.py](../tests/test_geografia.py) | the coordinate conversions, the wind direction conversion, the Web Mercator pixels and the interactive map file |
| [test_vuelo.py](../tests/test_vuelo.py) | full flights |
| [test_gui_backend.py](../tests/test_gui_backend.py) | the default parameters reproduce the Xitle II, the stability analysis, and the validation messages |
| [test_cargas.py](../tests/test_cargas.py) | the beam loads against cases with a known answer, the mass distribution, and the load envelope of the Xitle II |
| [test_resistencia.py](../tests/test_resistencia.py) | the buckling and flutter formulas, their trends, and the check of the Xitle II with its default materials and with others |
| [test_propulsion_gui.py](../tests/test_propulsion_gui.py) | every backend parameter has a field in PropulsionGUI, the plotted series exist in the results, and the time cursor follows the curves |

## Flight tests

[test_vuelo.py](../tests/test_vuelo.py) is the longest file. Its tests fall into a few groups.

The first group checks that a flight makes physical sense. Mass decreases during the burn and stays constant afterward, the events happen in order, the apogee is within a plausible range, and the parachute slows the descent.

The second group compares integrators. Several methods must agree with the reference flight within a tolerance, two runs in a row must give identical results, and my fixed-step methods must take the number of steps that `dt` and `dt_out` imply.

The third group covers the wind. A seed makes the wind repeatable, the mean wind is horizontal and points in the base direction, the direction conventions hold, and a profile changes the wind with height.

The fourth group covers the site. The impact coordinates are consistent with the distance and bearing, the simulated impact falls near the last GPS point of the real flight, a launch from another site does not show the real track, and a higher site raises the apogee.

The last group pins down fixes to the model. On the rail the rocket neither sinks nor leaves the axis. Propellant is consumed during the whole burn and in proportion to the impulse. The inertia drops as propellant is used. The fin centroid matches the trapezoid formula. The normal force restores the rocket for any angle of attack.

## Structural tests

[test_cargas.py](../tests/test_cargas.py) starts with beams whose loads can be worked out by hand: a beam pushed from the tail, one with drag at the nose and thrust at the tail, one resting on its base, a free beam with a transverse force at the tip, and a beam in free fall, which carries no load. Then it checks the rocket. The mass distribution keeps the mass and the center of gravity, the loads vanish at both ends in every case, the largest compression falls near the largest thrust and grows toward the tail, the gust raises the bending and not the compression, and on the rail there is only axial load.

[test_resistencia.py](../tests/test_resistencia.py) checks the classical buckling stress and the knockdown factors against hand values, a tube under pure compression and under pure bending, and the flutter speed against the formula and its trends with thickness, shear modulus, air pressure and span. It also checks the result for the Xitle II, with its sections, their materials and flight loads far from buckling, and that a different material changes it.

## Interface tests

[test_propulsion_gui.py](../tests/test_propulsion_gui.py) does not open a window. It checks the tables that define the form and the plots. Every field names a backend parameter and no rocket parameter is left without a field, so a parameter added to the backend and not to the form makes the suite fail and name it. The plot tests build a figure with the Agg backend and check that the cursor sits on the curve and that the rocket marker of the trajectory plot turns with the pitch angle.

## Running part of the suite

```bash
python -m pytest tests/test_integradores.py
python -m pytest tests -k viento
```

The integrator, catalog and atmosphere tests do not simulate a flight and finish in a few seconds.

The workflow that builds the executables does not run this suite. It runs the self test of each executable, which opens the window and simulates one flight.
