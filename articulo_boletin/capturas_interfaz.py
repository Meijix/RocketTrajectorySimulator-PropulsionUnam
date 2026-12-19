"""Capturas de la interfaz gráfica para la figura de la interfaz del artículo.

Abre la interfaz, recorre sus pestañas, corre el vuelo del Xitle II de la sección 5 y guarda
una imagen de cada pantalla en figuras/interfaz/. Necesita una pantalla; en un servidor sin ella:

    xvfb-run -a -s "-screen 0 2800x1800x24" python -m articulo_boletin.capturas_interfaz

Por omisión usa el modo claro, que es el que se imprime mejor sobre papel. Con el argumento
`oscuro` hace las mismas capturas en modo oscuro y las guarda en figuras/interfaz/oscuro/.
El modo se fija solo para esta corrida: no lee ni cambia el que recuerda la interfaz.

La captura se hace con `import` de ImageMagick. ESCALA = 2 duplica el tamaño de todo para
que el texto se lea bien impreso (la ventana de 1400 x 900 queda en 2800 x 1800 píxeles).
"""
import contextlib
import io
import os
import subprocess
import sys
import time

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras", "interfaz")
ESCALA = 2.0
MODO = "claro"


def main(modo=MODO):
    import customtkinter as ctk
    from Simulador.GUI import backend
    from Simulador.GUI.propulsion import app as ventana

    ventana.modo_guardado = lambda: modo          # el modo de esta corrida, sin leer el del usuario
    ventana.guardar_modo = lambda nuevo: None     # ni cambiarlo
    salida = SALIDA if modo == "claro" else os.path.join(SALIDA, modo)
    ctk.set_widget_scaling(ESCALA)
    ctk.set_window_scaling(ESCALA)
    os.makedirs(salida, exist_ok=True)
    app = ventana.App()
    app.geometry("1400x900+0+0")

    def asentar(segundos=1.2):
        fin = time.time() + segundos
        while time.time() < fin:
            app.update()
            time.sleep(0.03)

    def capturar(pestana, archivo):
        app.navegacion.elegir(pestana)
        asentar()
        subprocess.run(["import", "-window", "root", os.path.join(salida, archivo)], check=True)
        print("captura", archivo)

    asentar(2.0)
    capturar("Cohete", "1_cohete.png")
    capturar("Tablas de Datos", "2_tablas.png")
    capturar("Simulación", "3_simulacion.png")
    capturar("Análisis (CG-CP)", "4_analisis.png")

    # El vuelo se corre aquí mismo (la interfaz lo lanza en otro proceso) y se le entrega el resultado.
    # Se corre el vuelo de la sección 5 del artículo: atmósfera y viento del perfil HALAS (sin
    # ráfagas), elevación efectiva de 82.5 grados y Dormand-Prince 5(4).
    from articulo_boletin.vuelo_xitle import condiciones_halas
    c = condiciones_halas()
    c["viento"].update(rafaga_media_ms=0.0, rafaga_desviacion_ms=0.0, variacion_direccion_grados=0.0)
    backend.dia_de_vuelo.cargar_condiciones = lambda *a, **k: c
    parametros = dict(app.parametros(), rail_angle=c["lanzamiento"]["elevacion_riel_grados"],
                      rail_azimuth=c["lanzamiento"]["azimut_riel_grados"],
                      atm_delta_t=c["atmosfera"]["delta_T_ISA_K"],
                      atm_pressure_hpa=c["atmosfera"]["presion_sitio_Pa"] / 100.0,
                      integrator="RK45", wind_seed="1")
    with contextlib.redirect_stdout(io.StringIO()):
        df, resumen = backend.ejecutar_simulacion(parametros, dict(app.rutas), None, True)
    app.pestanas["Resultados"].mostrar(df, resumen)
    app.pestanas["Mapa"].mostrar(df, resumen)
    app.pestanas["Cargas"].mostrar(resumen)
    app.progreso.set(1)
    app.avisar(f"Simulación completada con {backend.etiqueta(resumen['integrador'])}: "
               f"apogeo {resumen['apogeo']:.0f} m en t = {resumen['t_apogeo']:.1f} s")
    capturar("Resultados", "5_resultados.png")
    capturar("Mapa", "6_mapa.png")
    capturar("Cargas", "7_cargas.png")
    app.destroy()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else MODO)
