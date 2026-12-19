# Code documentation

These pages describe how the simulator is put together, one section of the code per page. The main [README](../README.md) says what the simulator does, how a flight is computed and why it is built this way, and covers installation, usage and the comparison with the real flight. I wrote these pages for someone who wants to read or change the code.

| Page | Code it covers |
| --- | --- |
| [Architecture](architecture.md) | How the folders fit together, the state vector, axes and units, and the reasons behind the main design decisions |
| [Physics package](physics.md) | [Paquetes/PaqueteFisica/](../Paquetes/PaqueteFisica/), including structural loads and strength checks |
| [Integrators](integrators.md) | [Paquetes/PaqueteEDOs/](../Paquetes/PaqueteEDOs/) |
| [Utilities](utilities.md) | [Paquetes/utils/](../Paquetes/utils/) |
| [Running a flight from scripts](running-simulations.md) | [Simulador/src/](../Simulador/src/) and the output files |
| [Graphical interface](gui.md) | [Simulador/GUI/](../Simulador/GUI/) and the standalone executable |
| [Plots, animations and comparisons](analysis-scripts.md) | [Simulador/Visualizacion/](../Simulador/Visualizacion/), [Simulador/Resultados/](../Simulador/Resultados/), [Simulador/VarParams/](../Simulador/VarParams/) and [Simulador/CasosSimples/](../Simulador/CasosSimples/) |
| [Data files](data-files.md) | [Archivos/](../Archivos/) |
| [Tests](tests.md) | [tests/](../tests/) |
| [Extras](extras.md) | [Extras/](../Extras/) |

Two documents sit next to the code pages and are in Spanish.

| Document | Contents |
| --- | --- |
| [Xitle II design report](reporte-xitle2.md) | what the simulator says about the rocket and its 2024 flight. [reporte-latex/](reporte-latex/) holds the script that makes its figures and the LaTeX build of the PDF |
| [Bulletin article experiments](../articulo_boletin/LEEME.md) | the scripts behind the choice of integrator, the stiffness study, the validation against the measured flight and the drag comparison with OpenRocket |

The design report was written in November 2026 and revised in December 2026. Its numbers match the current code with the default integrator, Dormand-Prince 5(4), and wind seed 2024, and its comparison with OpenRocket uses the run of the bulletin article.

The code, its comments and its variable names are in Spanish. Each page gives the Spanish name next to its meaning the first time it appears.

All commands in these pages run from the repository root.
