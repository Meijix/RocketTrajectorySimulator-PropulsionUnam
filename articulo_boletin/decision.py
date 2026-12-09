"""Tabla de decisión del integrador con reglas explícitas (sección 3 del artículo).

Lee tablas/casos_referencia.csv (lo genera casos_referencia.py) y calcula, para cada
método y cada problema, cinco cantidades medidas. Cada una se convierte en una
calificación de 1 a 5 y la calificación total es el promedio ponderado.

Cantidad medida por criterio (todas sobre las configuraciones del método):

    Precisión en posición    media geométrica del error de posición en sus configuraciones
    Eficiencia               menor número de evaluaciones de f con que alcanza un error
                             de posición de 1 mm o menos
    Convergencia             orden observado: pendiente de log(error) contra log(dt)
    Consistencia física      media geométrica del error relativo de la energía mecánica final
    Estabilidad              error de posición en la peor de sus configuraciones

Regla de calificación:

    Precisión, eficiencia, consistencia y estabilidad son cantidades q que conviene que
    sean pequeñas y que varían varios órdenes de magnitud. Se califican en escala
    logarítmica entre el mejor y el peor de los seis métodos en ese problema:
        calificación = 1 + 4 (log q_peor - log q) / (log q_peor - log q_mejor)
    Los errores menores que el piso de redondeo (1e-11) se toman iguales al piso. A un
    método que no alcanza 1 mm en ninguna configuración se le asigna, en eficiencia, el
    costo de la configuración más cara de todo el experimento en ese problema.

    Convergencia: la calificación es el orden observado, acotado entre 1 y 5. Si el
    error ya está en el piso de redondeo con todos los pasos probados, recibe 5.

Uso (desde la raíz del repositorio):   python -m articulo_boletin.decision
"""
import os

import numpy as np
import pandas as pd

from articulo_boletin.casos_referencia import PISO, TABLAS, orden_observado

METODOS = ["Euler", "RK4", "DOPRI5", "DOP853", "BDF", "LSODA"]
CRITERIOS = ["Precisión en posición", "Eficiencia", "Convergencia", "Consistencia física", "Estabilidad"]
PESOS = {"Precisión en posición": 0.30, "Eficiencia": 0.20, "Convergencia": 0.15,
         "Consistencia física": 0.15, "Estabilidad": 0.20}
META_MM = 1e-3                 # m: precisión que pide el criterio de eficiencia
LAS_40 = ["paso fijo", "paso máximo", "paso libre"]


def media_geometrica(x):
    x = np.clip(np.asarray(x, dtype=float), PISO, None)
    return float(np.exp(np.mean(np.log(x))))


def cantidades(df):
    """Las cinco cantidades medidas, por problema y método."""
    filas = []
    for clave in df["problema"].unique():
        for metodo in METODOS:
            todo = df[(df["problema"] == clave) & (df["metodo"] == metodo)]
            base = todo[todo["modo"].isin(LAS_40)]
            err = base["error_pos"].replace([np.inf], np.nan).fillna(1e30)
            alcanzan = todo[todo["error_pos"] <= META_MM]
            mas_cara = float(df[df["problema"] == clave]["nfev"].max())
            escalon = base[base["modo"].isin(["paso fijo", "paso máximo"])].sort_values("dt")
            en_el_piso = bool((escalon["error_pos"] <= 5 * PISO).all())
            filas.append({
                "problema": clave, "metodo": metodo,
                "Precisión en posición": media_geometrica(err),
                "Eficiencia": float(alcanzan["nfev"].min()) if len(alcanzan) else mas_cara,
                "Convergencia": 5.0 if en_el_piso else orden_observado(escalon["dt"], escalon["error_pos"]),
                "Consistencia física": media_geometrica(base["error_energia"]),
                "Estabilidad": float(max(err.max(), PISO)),
            })
    return pd.DataFrame(filas)


def calificar(q):
    """Calificaciones de 1 a 5 por problema, con la regla del encabezado."""
    notas = q.copy()
    for clave, grupo in q.groupby("problema"):
        i = grupo.index
        for criterio in ["Precisión en posición", "Eficiencia", "Consistencia física", "Estabilidad"]:
            x = grupo[criterio].to_numpy(dtype=float)
            finitos = x[np.isfinite(x)]
            mejor, peor = finitos.min(), finitos.max()
            if peor == mejor:
                nota = np.full_like(x, 5.0)
            else:
                nota = 1 + 4 * (np.log(peor) - np.log(np.where(np.isfinite(x), x, peor))) / (np.log(peor) - np.log(mejor))
            notas.loc[i, criterio] = nota
        notas.loc[i, "Convergencia"] = np.clip(grupo["Convergencia"].to_numpy(dtype=float), 1, 5)
    notas["Total"] = sum(PESOS[c] * notas[c] for c in CRITERIOS)
    return notas


def resumen(notas, pesos=PESOS):
    """Promedio de las calificaciones sobre los tres problemas y total ponderado."""
    tabla = notas.groupby("metodo")[CRITERIOS].mean().loc[METODOS].T
    tabla.loc["Total ponderado"] = sum(pesos[c] * tabla.loc[c] for c in CRITERIOS)
    return tabla


if __name__ == "__main__":
    df = pd.read_csv(os.path.join(TABLAS, "casos_referencia.csv"))
    q = cantidades(df)
    notas = calificar(q)
    q.to_csv(os.path.join(TABLAS, "decision_cantidades.csv"), index=False)
    notas.to_csv(os.path.join(TABLAS, "decision_calificaciones.csv"), index=False)
    tabla = resumen(notas)
    tabla.insert(0, "Peso", [PESOS[c] for c in CRITERIOS] + [1.0])
    tabla.round(2).to_csv(os.path.join(TABLAS, "decision.csv"))
    pd.set_option("display.width", 200)
    print(q.round(12).to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    print()
    print(notas.round(2).to_string(index=False))
    print()
    print(tabla.round(2))
    # ¿Cambia el orden con otros pesos? (los otros pesos de la tesis y pesos iguales)
    otros = {"tesis, casos 2 y 3": dict(zip(CRITERIOS, [0.30, 0.20, 0.15, 0.25, 0.10])),
             "pesos iguales": dict(zip(CRITERIOS, [0.2] * 5))}
    for nombre, pesos in otros.items():
        total = resumen(notas, pesos).loc["Total ponderado"].sort_values(ascending=False)
        print(f"{nombre}: " + ", ".join(f"{m} {v:.2f}" for m, v in total.items()))
