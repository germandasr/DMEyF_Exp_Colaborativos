import pandas as pd

import time
import warnings
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import ParameterGrid
from sklearn.exceptions import ConvergenceWarning


def curva_ganancia(probabilidades, dataset, futuro):
    # Alinear cada predicción con la clase real del cliente en el mes evaluado.
    clases = dataset.loc[
        dataset["foto_mes"] == futuro, ["numero_de_cliente", "clase_ternaria"]
    ].set_index("numero_de_cliente")

    tabla = clases.loc[probabilidades.index].copy()
    tabla["probabilidad"] = probabilidades

    # En R, los clientes ya están ordenados por ID antes de ordenar por probabilidad.
    tabla = tabla.sort_index().sort_values(
        "probabilidad", ascending=False, kind="stable"
    )

    ganancia = tabla["clase_ternaria"].map({
        "BAJA+2": 1_072_500,
        "BAJA+1": -27_500,
        "CONTINUA": -27_500,
    })

    curva = ganancia.cumsum(skipna=False)
    curva.index = pd.RangeIndex(1, len(curva) + 1, name="envios")
    return curva.rename("ganancia_acumulada")

def suavizar_curva(curva, radio=500):
    """Promedia la ganancia de cada envío con sus vecinos a ambos lados."""
    ventana = 2 * radio + 1
    return curva.rolling(window=ventana, center=True, min_periods=ventana).mean()


def explorar_metamodelo(
    datos,
    nombre,
    columnas,
    grilla,
    referencia,
    ids_train,
    ids_valid,
    evaluar_ganancia,
    semilla,
):
    """
    Explorar una grilla de LR para una combinación de familias.

    evaluar_ganancia(probabilidades, clases):
        - probabilidades: Series indexada por ID.
        - clases: Series con clase_ternaria, en el mismo orden.
        - devuelve: ganancia máxima suavizada como un número.

    Devuelve:
        resultados: DataFrame con los resultados de todos los casos.
        mejores_parametros: dict de parámetros del modelo ganador.
        mejor_modelo: LR ganadora, ajustada sobre ids_train.
    """

    # Seleccionar clientes, entradas y objetivo para esta combinación.
    X_train_meta = datos.loc[ids_train, columnas]
    y_train_meta = datos.loc[ids_train, "clase01"]

    X_valid_meta = datos.loc[ids_valid, columnas]
    clases_valid_meta = datos.loc[ids_valid, "clase_ternaria"]

    # Expandir la grilla y agregar una sola referencia sin regularización.
    casos_meta = [
        ("grilla", parametros_meta)
        for parametros_meta in ParameterGrid(grilla)
    ]
    casos_meta.append(("referencia", referencia.copy()))

    filas_meta = []
    mejor_modelo_meta = None
    mejores_parametros_meta = None
    mejor_ganancia_meta = float("-inf")

    for numero_meta, (origen_meta, caso_meta) in enumerate(casos_meta, 1):
        # Usar la misma semilla en los casos que no configuren otra.
        parametros_modelo_meta = {
            "random_state": semilla,
            **caso_meta,
        }
        modelo_meta = LogisticRegression(**parametros_modelo_meta)

        # Medir el ajuste y registrar sus advertencias.
        with warnings.catch_warnings(record=True) as avisos_meta:
            warnings.simplefilter("always")

            inicio_meta = time.perf_counter()
            modelo_meta.fit(X_train_meta, y_train_meta)
            segundos_meta = time.perf_counter() - inicio_meta

        convergio_meta = not any(
            issubclass(aviso_meta.category, ConvergenceWarning)
            for aviso_meta in avisos_meta
        )

        # Predecir exclusivamente los clientes de validación.
        probabilidades_meta = pd.Series(
            modelo_meta.predict_proba(X_valid_meta)[:, 1],
            index=X_valid_meta.index,
            name="probabilidad",
        )

        # Aplicar el cálculo de ganancia recibido como argumento.
        ganancia_meta = evaluar_ganancia(
            probabilidades_meta,
            clases_valid_meta,
        )

        # Registrar parámetros, métrica y datos de ejecución.
        filas_meta.append({
            "combinacion": nombre,
            "caso": numero_meta,
            "origen": origen_meta,
            **parametros_modelo_meta,
            "ganancia_max_suavizada": ganancia_meta,
            "segundos_fit": segundos_meta,
            "iteraciones": int(modelo_meta.n_iter_[0]),
            "convergio": convergio_meta,
            "advertencias": " | ".join(
                str(aviso_meta.message) for aviso_meta in avisos_meta
            ),
        })

        # Conservar el candidato con mayor ganancia en validación.
        if ganancia_meta > mejor_ganancia_meta:
            mejor_ganancia_meta = ganancia_meta
            mejor_modelo_meta = modelo_meta
            mejores_parametros_meta = parametros_modelo_meta.copy()

        # Mostrar una línea de avance por caso.
        # print(
        #     f"{nombre} | {numero_meta}/{len(casos_meta)} | "
        #     f"ganancia={ganancia_meta:,.2f} | "
        #     f"fit={segundos_meta:.3f}s | "
        #     f"convergió={convergio_meta}",
        #     flush=True,
        # )

    resultados_meta = pd.DataFrame(filas_meta)

    return (
        resultados_meta,
        mejores_parametros_meta,
        mejor_modelo_meta,
    )