# Architecture

## Layers

The repository has two layers. `Paquetes/` holds the library, which knows nothing about a particular rocket or launch. `Simulador/` holds everything that uses the library for the Xitle II, including the scripts, the graphical interface and the saved results.

```text
Paquetes/
  PaqueteFisica/   rocket, components, flight, atmosphere, wind, rail, structural loads, strength checks
  PaqueteEDOs/     my ODE integrators and the catalog of all nine methods
  utils/           saving and loading results, coordinates, drawing
Simulador/
  src/             Xitle II definition, launch conditions, flight scripts
  GUI/             two windows (PropulsionGUI.py, ModernGUI.py), backend.py and mapa.py
  Visualizacion/   plots, animations, integrator comparison
  Resultados/      saved runs, structural loads and the comparison with the measured flight
  VarParams/       parameter sweeps (unfinished)
  CasosSimples/    test problems with analytical solutions
articulo_boletin/  experiments of the bulletin article
Archivos/          thrust curves, Cd table, materials, real flight data
Extras/            loose analysis scripts and prototypes
tests/             pytest suite
empaquetado/       PyInstaller recipe for the standalone executable
docs/              these pages and the Xitle II design report
```

`articulo_boletin/` sits outside both layers. Its scripts use the library and the interface backend as they are, to produce the tables and figures of an article. Its own [LEEME](../articulo_boletin/LEEME.md) describes them.

## How a flight is computed

A flight needs four objects.

1. A `Cohete` (rocket), built from a dictionary of components plus three CSV tables for thrust, drag coefficient and motor mass. It also holds the launch rail and the parachutes.
2. An `atmosfera` (atmosphere) for the site and the day.
3. A `Viento` (wind).
4. A `Vuelo` (flight), which receives the other three.

`Vuelo.fun_derivs` is the right-hand side of the equations of motion. Given a time and a state it updates the rocket mass, evaluates the forces and returns the derivative of the state. `Vuelo.simular_vuelo` takes the initial state, the maximum time, the step and the name of the integrator. It hands `fun_derivs` to that integrator, integrates until the rocket hits the ground and returns the times, the states and a set of derived quantities such as forces, Mach number and angle of attack.

Two more steps work on the finished trajectory and do not change it. [cargas.py](../Paquetes/PaqueteFisica/cargas.py) computes the compression, shear and bending moment along the rocket during the ascent, and [resistencia.py](../Paquetes/PaqueteFisica/resistencia.py) checks the fuselage against buckling and the fins against flutter with those loads.

There are two ways to reach `simular_vuelo`. The scripts in [Simulador/src/](../Simulador/src/) import a rocket that is already built and write CSV and JSON files. The interface goes through [Simulador/GUI/backend.py](../Simulador/GUI/backend.py), which builds the same objects from the form fields, runs the flight and the structural steps, and returns a pandas DataFrame and a summary. The tests and the article scripts use the backend too, so they exercise the same path as the window.

## State vector

The state has eight entries.

| Index | Name | Meaning | Unit |
| --- | --- | --- | --- |
| 0 | x | horizontal position along the rail azimuth | m |
| 1 | y | horizontal position across, to the left of x | m |
| 2 | z | height above the launch site | m |
| 3 to 5 | vx, vy, vz | velocity | m/s |
| 6 | theta | pitch angle from the horizontal | rad |
| 7 | omega | pitch rate | rad/s |

The rocket rotates only in the x-z plane. The y coordinate changes when a crosswind drags the rocket sideways, but there is no yaw or roll.

## Axes and conventions

The origin is the launch site. The x axis points in the horizontal direction the rail leans toward, y is horizontal and to the left of x, and z is up. The rail azimuth is a compass bearing measured clockwise from north, and [Paquetes/utils/geografia.py](../Paquetes/utils/geografia.py) uses it to turn x and y into latitude and longitude.

Positions along the rocket are measured from the nose tip toward the tail. Every component stores the position of its front end in that system, and its own center of gravity and center of pressure relative to that front end.

The wind class takes the direction the wind blows toward, measured from the x axis toward +y. Weather data gives the direction the wind comes from, measured from north. The function `direccion_viento_simulador` converts one into the other.

Angles are radians inside the physics code and degrees in the form fields, the conditions file and the exported tables. Everything else is in SI units.

## Why it is built this way

Each of these choices answers a problem I ran into. The page that covers the code gives the details.

| Choice | Reason |
| --- | --- |
| The library does not know about the Xitle II | A different rocket is a new definition file or a new set of form values, with no change to the physics. |
| The mass, center of gravity and inertia are updated inside `fun_derivs` | Every integrator sees the right mass at every evaluation, including the intermediate stages of a Runge-Kutta step. |
| Propellant burns in proportion to the delivered impulse | The motor mass table lasts 10 s and the thrust curve 21.6 s. Read as given, the mass would stop falling at 10 s with the motor still burning. |
| Gusts are drawn once per second and interpolated | An integrator evaluates the derivatives several times per step and may repeat a step, so the wind has to be the same every time it is asked for the same instant. |
| One catalog of methods in [metodos.py](../Paquetes/PaqueteEDOs/metodos.py) | SciPy's `RK45` is Dormand-Prince and not Fehlberg. With one catalog, a name means the same method in the simulator, the interface, the comparisons and the tests. |
| Dormand-Prince 5(4) is the default and the error control sets the step | The model is not stiff, so an explicit method is enough, and this one is the cheapest with accuracy to spare. The earlier default, DOP853 with a maximum step of 0.01 s, gives the same apogee to 0.06 m with about twenty times the evaluations. |
| The SciPy methods start with a small first step and a cap of 1 s | At t = 0 the rocket sits still on the rail and the derivatives are zero. Without that guide a method can take a huge step and skip the ignition. LSODA takes one of 100 s. |
| With the SciPy methods the flight is integrated in phases that end at apogee and at the main parachute height | Each parachute opens exactly at its event and the integration restarts from there. |
| The flight class has its own loops and does not call `resolver` | It has to open parachutes at events and save points at fixed intervals. |
| All the computation of the interface is in a backend that does not import tkinter | It can be tested and used from a script without a window, and both interfaces give the same result. |
| The interface runs the simulation in a separate process | Calling the simulator from a thread of the interface is not safe with Tk, and the window stays responsive. |
| The executable is a folder and not a single file | The simulation starts a new process on every run, and a single-file build would unpack itself each time. |
| The structural loads put the drag at the nose tip and add a design gust | These are the unfavourable cases. Drag at the tip gives the largest compression in the forward sections, and without the gust there is almost no bending to check. |

## Imports

Most scripts add the repository root to `sys.path` before importing, so they work both as `python -m Simulador.src.VueloLibre` and as a plain file path. The packages are imported by their full name, for example `Paquetes.PaqueteFisica.vuelo`.
