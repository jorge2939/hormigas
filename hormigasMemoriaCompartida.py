import random
import multiprocessing
import multiprocessing.sharedctypes
import os
import time
import numpy as np

# ─────────────────────────────────────────────
# Variables globales compartidas entre procesos
# En C esto era simplemente las variables globales del .c
# que todos los hilos leían sin copiar nada
# ─────────────────────────────────────────────
_pesos_shared    = None
_valores_shared  = None
_feromonas_shared = None
_capacidad_shared = None
_params_shared   = None  # (alfa, beta, n)

def _init_worker(pesos_arr, valores_arr, feromonas_arr, capacidad, params):
    """
    Se ejecuta UNA SOLA VEZ cuando el worker nace.
    Guarda referencias a la memoria compartida.
    Equivalente a que los hilos de C ya tenían acceso
    a las variables globales sin hacer nada especial.
    """
    global _pesos_shared, _valores_shared, _feromonas_shared
    global _capacidad_shared, _params_shared
    _pesos_shared     = np.frombuffer(pesos_arr,    dtype=np.int32)
    _valores_shared   = np.frombuffer(valores_arr,  dtype=np.int32)
    _feromonas_shared = np.frombuffer(feromonas_arr, dtype=np.float64)
    _capacidad_shared = capacidad
    _params_shared    = params  # (alfa, beta, n)


def _ejecutar_hormiga(_):
    """
    Construye la solución de UNA hormiga usando numpy.
    Lee feromonas directamente de memoria compartida — sin copiar.
    """
    alfa, beta, n = _params_shared
    capacidad     = _capacidad_shared

    solucion    = np.zeros(n, dtype=np.int8)
    peso_actual = 0
    candidatos  = np.ones(n, dtype=bool)  # máscara booleana

    while True:
        # Filtrar candidatos válidos con numpy (sin loop de Python)
        peso_restante = capacidad - peso_actual
        mascara = candidatos & (_pesos_shared <= peso_restante)

        if not mascara.any():
            break

        idx_validos = np.where(mascara)[0]

        # Cálculo vectorizado de probabilidades
        tau = _feromonas_shared[idx_validos] ** alfa
        eta = (_valores_shared[idx_validos] / _pesos_shared[idx_validos]) ** beta
        atractivos = tau * eta

        suma = atractivos.sum()
        if suma == 0:
            seleccionado = np.random.choice(idx_validos)
        else:
            probs = atractivos / suma
            seleccionado = np.random.choice(idx_validos, p=probs)

        solucion[seleccionado]  = 1
        peso_actual            += _pesos_shared[seleccionado]
        candidatos[seleccionado] = False

    return solucion.tolist()


class ACO_Mochila:
    def __init__(self, pesos, valores, capacidad, alfa=1.0, beta=2.0, Rho=0.1, q=10):
        self.capacidad = capacidad
        self.n         = len(pesos)
        self.alfa      = alfa
        self.beta      = beta
        self.Rho       = Rho
        self.q         = q
        self.mejor_solucion_global = None
        self.mejor_valor_global    = 0

        # ── Memoria compartida (sin serialización por hormiga) ──
        # Equivalente a las variables globales en el .c que todos
        # los hilos leían sin copiar: aviones, equipajes, vuelos
        self._pesos_arr   = multiprocessing.RawArray('i', pesos)
        self._valores_arr = multiprocessing.RawArray('i', valores)
        self._feromonas_c = multiprocessing.RawArray('d', [1.0] * self.n)

        # Vista numpy local (solo el proceso principal la escribe)
        self.feromonas = np.frombuffer(self._feromonas_c, dtype=np.float64)
        self.pesos     = np.frombuffer(self._pesos_arr,   dtype=np.int32)
        self.valores   = np.frombuffer(self._valores_arr, dtype=np.int32)

        # Workers: 50% de núcleos — equilibrio calor/velocidad
        # Subilo a cpu_count() si querés más velocidad y tu PC aguanta
        self.num_workers = max(1, (os.cpu_count() or 4) // 2)

        # Límite de hormigas activas simultáneas (independiente de workers)
        # Igual que en C: sem_init con un valor distinto al pool de hilos
        self.max_hormigas_activas = self.num_workers

        self.limpiar_cada = 20

    def _crear_pool(self):
        """Crea el pool pasando la memoria compartida a cada worker."""
        return multiprocessing.Pool(
            processes=self.num_workers,
            initializer=_init_worker,
            initargs=(
                self._pesos_arr,
                self._valores_arr,
                self._feromonas_c,
                self.capacidad,
                (self.alfa, self.beta, self.n)
            )
        )

    def resolver(self, iteraciones=50, num_hormigas=10):
        pool = self._crear_pool()

        for i in range(iteraciones):

            self.Creacion_hormigas_actividad(num_hormigas, pool)
            self.Evaporacion_feromona()
            self.Acciones_demonio()

            print(f"\rPropagando colonia... Iteración {i+1}/{iteraciones} | "
                  f"Mejor Valor: {self.mejor_valor_global} | "
                  f"Workers: {self.num_workers}", end="")

            # Pausa entre lotes — equivalente al usleep(50000) del proyecto C
            time.sleep(0.05)

            # Limpieza periódica — equivalente al sem_destroy + sem_init del proyecto C
            if (i + 1) % self.limpiar_cada == 0 and (i + 1) < iteraciones:
                print(f"\nReiniciando pool en iteración {i+1}...")
                pool.close()
                pool.join()
                pool = self._crear_pool()

        pool.close()
        pool.join()

        print("\n\nProceso completado.")
        return self.mejor_solucion_global, self.mejor_valor_global

    def Creacion_hormigas_actividad(self, num_hormigas, pool):
        # Ya no se manda ningún dato — los workers leen directo de memoria compartida
        # Equivalente a que los hilos de C leían aviones[] sin recibir nada por parámetro
        self.soluciones_iteracion = pool.map(_ejecutar_hormiga, range(num_hormigas))

    def Evaporacion_feromona(self):
        # Vectorizado con numpy — sin loop de Python
        self.feromonas *= (1 - self.Rho)

    def Acciones_demonio(self):
        valores_np = self.valores  # vista numpy, sin copia

        for sol in self.soluciones_iteracion:
            sol_np = np.array(sol, dtype=np.int8)
            valor_actual = int((sol_np * valores_np).sum())
            if valor_actual > self.mejor_valor_global:
                self.mejor_valor_global    = valor_actual
                self.mejor_solucion_global = sol

        if self.mejor_solucion_global:
            mejor_np = np.array(self.mejor_solucion_global, dtype=np.int8)
            # Refuerzo vectorizado sobre los ítems seleccionados
            self.feromonas += mejor_np * (self.q * self.mejor_valor_global / 100)


def leer_instancia_txt(nombre_archivo):
    with open(nombre_archivo, 'r') as f:
        lineas = [l.strip() for l in f.readlines() if l.strip()]

    capacidad       = int(lineas[0])
    valor_optimo_ref = int(lineas[1])
    pesos           = [int(x) for x in lineas[2].replace(',', ' ').split()]
    valores         = [int(x) for x in lineas[3].replace(',', ' ').split()]

    return capacidad, pesos, valores, valor_optimo_ref


# IMPORTANTE: obligatorio en Windows/macOS con multiprocessing
if __name__ == "__main__":
    archivo = "instancia_grande.txt"

    try:
        cap_max, p, v, opt = leer_instancia_txt(archivo)

        inicio = time.time()

        colonia = ACO_Mochila(p, v, cap_max)
        sol_final, val_final = colonia.resolver(iteraciones=100, num_hormigas=20)
        fin = time.time()
        tiempo_total = fin - inicio
        print(f"Resultados para {archivo}:")
        print(f"Valor obtenido:          {val_final}")
        print(f"Valor óptimo referencia: {opt}")
        print(f"Diferencia:              {opt - val_final}")
        print(f"Tiempo de ejecución: {tiempo_total:.2f} segundos")
        

    except FileNotFoundError:
        print(f"No se encontró el archivo {archivo}")