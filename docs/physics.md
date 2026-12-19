# Physics package

[Paquetes/PaqueteFisica/](../Paquetes/PaqueteFisica/) contains the model of the rocket and its surroundings, and two modules that work on a finished trajectory. Each file holds one class, one family of classes or one calculation.

| File | Contents |
| --- | --- |
| [componentes.py](../Paquetes/PaqueteFisica/componentes.py) | `Componente` and its subclasses `Cono`, `Cilindro`, `Aletas`, `Boattail` |
| [cohete.py](../Paquetes/PaqueteFisica/cohete.py) | `Cohete` and `Parachute` |
| [atmosfera.py](../Paquetes/PaqueteFisica/atmosfera.py) | `atmosfera` |
| [viento.py](../Paquetes/PaqueteFisica/viento.py) | `Viento` |
| [riel.py](../Paquetes/PaqueteFisica/riel.py) | `Torrelanzamiento` |
| [vuelo.py](../Paquetes/PaqueteFisica/vuelo.py) | `Vuelo` |
| [cargas.py](../Paquetes/PaqueteFisica/cargas.py) | compression, shear and bending moment along the rocket during the ascent |
| [resistencia.py](../Paquetes/PaqueteFisica/resistencia.py) | fuselage buckling and fin flutter checks with those loads |
| [atmosfera_alex.py](../Paquetes/PaqueteFisica/atmosfera_alex.py) | an earlier atmosphere script by a teammate, kept for reference and not imported anywhere |

## Components

A component has a name, a mass and the position of its front end, given as a three-entry array whose z entry is the distance from the nose tip. On creation it computes four things in its own coordinates.

| Attribute | Meaning |
| --- | --- |
| `CG` | center of gravity |
| `CP` | center of pressure |
| `CN` | normal force coefficient slope |
| `Ix` | moment of inertia about a transverse axis through its own CG |

`Cono` is the nose. Its CG sits at three quarters of its length from the tip. Its CP depends on the shape, with a factor of 2/3 for a cone (`conica`), 0.466 for an ogive (`ogiva`), 0.5 for a parabola (`parabolica`) and 0.333 for an ellipse (`eliptica`). Its `CN` is 2 for every shape.

`Cilindro` is a tube with an outer and an inner diameter. It serves for body tubes and, with inner diameter zero, for solid internal parts such as avionics, payload and packed parachutes. A cylinder contributes no normal force.

`Aletas` is the whole fin set. It takes the body diameter, the number of fins, the semispan, the root and tip chords and `X_R`, the distance the leading edge moves back between root and tip. `CP` and `CN` follow the Barrowman formulas, including the body interference factor. The last argument, `mid_sweep`, is ignored. I kept it so older calls still work, and the sweep now comes from `X_R`.

`Boattail` is the tail cone. Its `CN` is negative because the body narrows, which moves the center of pressure of the rocket forward.

Each component also has a `bottom` attribute, the position of its rear end. The scripts use `bottom[2]` to place the next component.

## Rocket

`Cohete` receives a name, a type string, the dictionary of all components, the dictionary of external components, the paths of the three tables and the rail.

```python
Xitle = Cohete("Xitle", "hibrido", componentes, componentes_externos,
               tabla_Cd_fpath, tabla_empuje_fpath, tabla_masa_fpath, riel)
```

The component dictionary must contain the keys `Nariz`, `Boattail`, `oxidante` and `grano`. The first gives the reference area, the second gives the total length, and the last two are the propellant masses that change during the burn.

The rocket adds up its components to get these values.

| Attribute | How it is computed |
| --- | --- |
| `masa` | sum of component masses |
| `CG` | mass-weighted average of component CGs |
| `Ix` | sum of component inertias moved to the rocket CG with the parallel axis theorem |
| `CP` | average of component CPs weighted by `CN` |
| `CN` | sum of component `CN` |
| `A` | cross section of the nose base |

### Motor tables

`cargar_tablas_motor` reads the thrust curve (columns `time` and `thrust`) and the mass table (columns `Time (s)`, `Oxidizer Mass (kg)` and `Fuel Mass (kg)`). It stores the burnout time `t_MECO` and the total impulse `I_total`, integrated with the trapezoid rule.

The two tables of the Xitle II do not last the same. The mass table comes from a motor simulation of 10 s and the thrust curve from a static test of 21.6 s. When the durations differ by more than 5 %, the rocket sets `masa_segun_impulso` and ignores the time axis of the mass table. It keeps the first and last masses and burns propellant in proportion to the impulse delivered so far. When the durations match, it interpolates the mass table as given.

`calc_empuje_magn(t)` interpolates the thrust and returns zero after burnout. `calc_Cd(mach)` interpolates the drag table (columns `mach` and `cd`).

`actualizar_masa(t)` sets the oxidizer and grain masses for time `t` and then recomputes mass, CG and inertia. The flight calls it inside every derivative evaluation, so every integrator sees the right mass at every stage.

### Propellant geometry

The shape of the propellant changes with its mass, not only its weight. The oxidizer that is left sits at the rear of the tank. Its column shortens in proportion to its mass and its bottom does not move, so its center moves toward the tail. The fuel grain is a hollow cylinder that burns from its central port. Its outer radius and length stay fixed and the port widens so that the mass is proportional to `r_ext² - r_int²`. Both changes enter the CG and the inertia of the rocket at every instant.

`flujo_masico(t)` returns the propellant mass flow in kg/s, which the jet damping uses. `coef_amortiguamiento_aero()` returns the sum of `CN * d²` over the components with normal force, where `d` is the distance from the component CP to the rocket CG. It is the geometric factor of the aerodynamic pitch damping.

### Parachutes

The rocket carries up to two parachutes. `agregar_paracaidas(p)` attaches the drogue, which opens at apogee. `agregar_paracaidas_principal(p, altura)` attaches the main parachute, which opens when the rocket descends through `altura` metres above the site while the drogue stays open. If the apogee is below that height, the main opens at apogee. `quitar_paracaidas()` removes both and gives a free flight.

`Parachute(cd, area_trans, k_llenado=8.0, exponente=6.0, exponente_velocidad=0.9)` holds a drag coefficient, an area and an inflation model. A parachute does not open at once. Its drag area grows from zero to `cd * area_trans` during a fill time.

| Method | Result |
| --- | --- |
| `tiempo_llenado(velocidad)` | fill time `k_llenado * D / v^0.9`, with the nominal diameter `D` in feet and the airspeed at opening `v` in feet per second (Knacke, for flat circular solid canopies), capped at 3 s |
| `area_arrastre(transcurrido, t_llenado)` | drag area after `transcurrido` seconds, `cd * area_trans * (transcurrido / t_llenado)^6` (Ludtke) |

The formula of the fill time is not dimensionless, so the class converts metres to feet. With `k_llenado = 0` the parachute opens instantly. I use the inflation model because an instant opening overstates the opening load. For the main parachute of the Xitle II it gives about 2230 N against about 1700 N with inflation.

## Atmosphere

`atmosfera()` with no arguments is the International Standard Atmosphere at sea level, built from eight layers up to 84.852 km. Three optional arguments adapt it to a launch.

| Argument | Meaning |
| --- | --- |
| `altitud_sitio` | site altitude above sea level in metres |
| `delta_T` | temperature offset from the standard, in kelvin, applied at every height |
| `presion_sitio` | measured pressure at the site in pascals |

`calc_propiedades(z)` returns temperature, density, pressure and speed of sound at height `z` above the site. It converts the geometric altitude to geopotential altitude, takes the temperature from the layer table plus the offset, and gets the pressure by integrating hydrostatic equilibrium layer by layer starting from the site pressure. Density comes from the ideal gas law. Above the last layer it returns the values of the layer top, and `h_max` tells the flight where aerodynamic forces stop.

## Wind

`Viento` produces a horizontal wind with gusts as a function of time and height.

| Argument | Meaning |
| --- | --- |
| `vel_base` | base speed in m/s |
| `ang_base` | direction the wind blows toward, in degrees from the x axis |
| `vel_mean`, `vel_var` | mean and standard deviation of the gust added to the base speed |
| `var_ang` | standard deviation of the direction in degrees |
| `dt_rafaga` | seconds between gust samples, 1 by default |
| `semilla` | seed for the random generator |
| `perfil` | optional list of (height above site, speed, direction) levels |

With `ang_base` at 0 the wind pushes the rocket along its flight direction. At 180 it is a headwind, and at 90 or 270 it is a crosswind.

Every `dt_rafaga` seconds the class draws a gust speed, a direction deviation and a tilt of up to 20 degrees from the horizontal. `vector_en(t, z)` interpolates between the two nearest samples, so asking for the same time twice gives the same wind. Integrators need that because they evaluate the derivatives several times per step and may repeat a step. If a profile was given, the base wind is interpolated between its levels at height `z`.

`reiniciar_rafagas` clears the samples at the start of each simulation. With a seed, each run repeats the same gust series. Without one, each run draws a new series.

## Rail

`Torrelanzamiento(longitud, angulo)` stores the rail length in metres and its elevation in degrees. The rail logic itself lives in the flight class, described [below](#on-the-rail).

## Flight

`Vuelo(vehiculo, atmosfera, viento)` holds the equations of motion and the integration loop.

### Forces

`fun_derivs(t, state)` returns the derivative of the state. It updates the rocket mass, gets the wind at that time and height, and subtracts it from the velocity to get the velocity relative to the air. Then it adds four accelerations.

- Thrust acts along the rocket axis, `(cos theta, 0, sin theta)`.
- Drag has magnitude `0.5 * rho * v² * A * Cd` and points against the relative velocity. Each open parachute adds `0.5 * rho * v²` times its current drag area.
- The normal force has magnitude `0.5 * rho * v² * A * CN * |sin alpha|`, where alpha is the angle of attack. It lies in the pitch plane, perpendicular to the relative velocity, on the side that turns the nose back toward the airflow.
- Gravity follows the inverse square law with the height above sea level.

The angular acceleration comes from the torque of drag and normal force about the center of gravity. The lever arm is the vector from CG to CP, rotated from body coordinates to ground coordinates. The torque divided by `Ix` gives the pitch acceleration.

### Pitch damping

`torca_amortiguamiento` adds a moment that opposes the pitch rate, `-(C_aero + C_chorro) * omega`.

The aerodynamic part comes from the rotation itself. A component at distance `d` from the CG moves sideways at `omega * d`, which changes its local angle of attack and its normal force. Summed over the components, `C_aero = 0.5 * rho * v * A * sum(CN * d²)`.

The jet part exists only while the motor burns. The exhaust carries angular momentum away, and `C_chorro = mdot * l²`, with `mdot` the mass flow and `l` the distance from the nozzle exit to the CG.

Both coefficients are those of Mandell, Caporaso and Bengen, *Topics in Advanced Model Rocketry* (MIT Press, 1973), which OpenRocket also uses. Setting `vuelo.amortiguamiento = False` turns the two moments off.

### On the rail

The rocket counts as on the rail while its distance from the origin is at most the rail length. During that phase it does not rotate, and `restringir_al_riel` keeps only the component of the acceleration along the rail axis. If the rocket is at the base and that component is negative, the acceleration is set to zero, so the rocket waits until thrust exceeds its weight.

### Integration

`simular_vuelo(estado, t_max, dt, dt_out, integrador)` resets the flight, picks the integration routine by name and then computes the derived quantities.

For `Euler`, `RungeKutta2`, `RungeKutta4` and `RKF45` it calls `_integrar_propio`. The step `dt` is the fixed step for the first three and the initial and maximum step for RKF45. Points are saved every `dt_out` seconds, and only the step that would cross a save time is shortened. Apogee is the first step above 5 m where the height decreases, and the drogue opens there. The main parachute opens at the first step below its deployment height. Impact is found by linear interpolation inside the step where z turns negative.

For `RK45`, `RK23`, `DOP853`, `LSODA` and `BDF` it calls `_integrar_scipy`, which runs `solve_ivp` in phases. The first phase ends at the apogee event, where the vertical velocity crosses zero downward above 5 m. The drogue opens there if the rocket has one. If there is a main parachute, the next phase ends when the rocket descends through its deployment height, and the main opens. The last phase ends at the impact event, where z crosses zero after the first second. Each phase starts from the final state of the one before, so a parachute acts from the exact instant of its event. The step is set by the error control of `solve_ivp`, with the tolerances `Vuelo.rtol = 1e-6` and `Vuelo.atol = 1e-9` and a loose cap `Vuelo.paso_maximo = 1` s. Here `dt` is only the first step of each phase. It has to be small, because at t = 0 the rocket sits still on the rail, the derivatives are zero and a method without that guide can take a huge step and skip the ignition. The trajectory is saved every `dt_out` seconds with the continuous interpolant of the method, plus the exact time of each event. `BDF` is the exception: its step is also capped by `dt`, because with a free step its Newton iteration can fail at the discontinuities.

After integrating, the method walks along the saved trajectory and evaluates forces, angles and mass at each point with the same functions the integration used. It returns a tuple of 19 lists.

| Position | Name | Contents |
| --- | --- | --- |
| 0 | `tiempos` | times |
| 1 | `sim` | states |
| 2, 3 | `CPs`, `CGs` | axial positions of CP and CG |
| 4 | `masavuelo` | mass |
| 5, 6, 7 | `viento_vuelo_mags`, `viento_vuelo_dirs`, `viento_vuelo_vecs` | wind speed, direction and vector |
| 8, 9, 10 | `Tvecs`, `Dvecs`, `Nvecs` | thrust, drag and normal force vectors |
| 11 | `accels` | linear acceleration |
| 12 | `palancas` | lever arm from CG to CP |
| 13 | `accangs` | angular acceleration |
| 14, 15 | `Gammas`, `Alphas` | flight path angle and angle of attack |
| 16 | `torcas` | torque |
| 17, 18 | `Cds`, `Machs` | drag coefficient and Mach number |

The flight object also keeps `tiempo_salida_riel`, `tiempo_apogeo`, `tiempo_despliegue_main`, `tiempo_impacto` and `apogeo`, plus `pasos` and `evaluaciones`, the number of steps and of derivative evaluations of the last run. `fuerzas_paracaidas` holds the parachute force at each saved point, from which the interface takes the opening loads.

## Structural loads

[cargas.py](../Paquetes/PaqueteFisica/cargas.py) takes a simulated trajectory and computes what each cross section of the rocket carries during the ascent.

| Quantity | Meaning |
| --- | --- |
| `compresion(s)` | axial force, positive when the section is compressed, in N |
| `cortante(s)` | transverse force in the pitch plane, in N |
| `momento(s)` | bending moment in the pitch plane, in N·m |

The coordinate `s` runs from the nose tip toward the tail. The rocket is treated as a free beam. At each instant the external forces of the simulator are placed on the beam, the rigid body accelerations they produce give the inertia forces, and cutting the beam at `s` gives the internal loads. All three vanish at both ends because the beam is free.

Where each force acts is an assumption.

- Thrust enters at the rear end of the fuselage.
- The axial aerodynamic force, which is nearly all the drag, acts at the nose tip. This is the least favourable distribution for the compression of the forward sections.
- The transverse aerodynamic force is split among nose, fins and boattail in proportion to their normal force coefficient, each at its own center of pressure.
- Pitch damping uses the same local forces that give the damping moment in the flight.
- The mass of each component is spread along its length with a linear density that keeps its center of gravity.

On the rail there is only axial load, since the rail takes the lateral forces.

| Function | Result |
| --- | --- |
| `cargas_en_instante(vuelo, t, estado, rafaga=0.0)` | the three loads along the rocket at one instant |
| `envolvente(vuelo, tiempos, sim, paso=0.05, rafaga=9.0)` | the largest value of each load at each section over the ascent, when it happened, and the full loads at the most demanding instants |
| `secciones(cohete)` | the fuselage sections as name, start and end, to label plots |

With the simulated wind the angle of attack is small and so is the bending. For that reason `envolvente` computes the loads twice, once with the simulated wind and once with a lateral design gust of `rafaga` m/s applied at every instant of the ascent. The gust arrives at once, so the rocket flies for a moment at the angle of attack that results from adding the gust to its airspeed, without having turned. The second result is under the key `con_rafaga`.

The analysis is quasi-static. It leaves out vibration and the elastic deformation of the fuselage, and it covers only the ascent up to apogee. The parachute opening load comes from the descent simulation.

## Strength checks

[resistencia.py](../Paquetes/PaqueteFisica/resistencia.py) compares those loads with what the structure can take. The materials, the fin thickness and the safety factor of 1.5 come from [estructura_xitle.json](../Archivos/estructura_xitle.json). Each check returns a margin.

```text
margin = strength / (safety factor * load) - 1
```

A positive margin means the part holds the load multiplied by the safety factor.

`verificar_fuselaje` checks every cylindrical section under combined compression and bending. It uses the classical buckling stress of a thin-walled cylinder, `E * t / (R * sqrt(3 * (1 - nu²)))`, reduced by the empirical knockdown factors of NASA SP-8007 for imperfections, and it also compares the total stress with the compressive strength of the material. It takes the largest compression and the largest moment of the whole ascent for each section. They do not occur at the same instant, so combining them is conservative. The nose and the boattail are not cylinders and are not checked.

`verificar_flameo` compares the airspeed of the rocket along the ascent with the flutter speed of NACA TN 4197, which depends on the shear modulus of the fin material, the fin geometry and the air pressure and speed of sound at each height. It returns the point closest to flutter and the smallest fin thickness that meets the safety factor. Many calculators carry an extra factor of 2 in that formula, which gives a flutter speed larger by the square root of 2. The module uses the form without it, which is the conservative one, and `factor_2=True` selects the other.

`verificar(vuelo, envolvente, alturas, velocidades)` runs both checks and `texto_resumen` turns the result into a few lines of text.

Two limits apply. The buckling formula is for an isotropic material and is used for carbon fiber with the modulus of the laminate, which is an approximation. The flutter formula is an estimate for thin fins in subsonic flow and is only a guide near Mach 1.
