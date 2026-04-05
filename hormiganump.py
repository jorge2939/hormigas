import random
import time
import numpy as np

class ACO_Mochila:
    def __init__(self, pesos, valores, capacidad, alfa=1.0, beta=2.0, Rho=0.1, q=10):
        self.capacidad = capacidad
        self.n         = len(pesos)
        self.alfa      = alfa
        self.beta      = beta
        self.Rho       = Rho
        self.q         = q

        # Convertir a numpy desde el inicio — sin copias innecesarias después
        # Equivalente a cargar los datos en memoria global una sola vez en C
        self.pesos   = np.array(pesos,   dtype=np.int32)
        self.valores = np.array(valores, dtype=np.int32)

        # eta es fija (no cambia nunca) — se calcula una sola vez aquí
        # En el original se recalculaba en CADA hormiga en CADA iteración
        self.eta_base = (self.valores / self.pesos) ** self.beta

        self.feromonas             = np.ones(self.n, dtype=np.float64)
        self.mejor_solucion_global = None
        self.mejor_valor_global    = 0

    # --- Procedimiento ACO_Meta_heuristic() ---
    def resolver(self, iteraciones=50, num_hormigas=10):
        for i in range(iteraciones):
            self.Creacion_hormigas_actividad(num_hormigas)
            self.Evaporacion_feromona()
            self.Acciones_demonio()

            print(f"\rPropagando colonia... Iteración {i+1}/{iteraciones} | "
                  f"Mejor Valor: {self.mejor_valor_global}", end="")

        print("\n\nProceso completado.")
        return self.mejor_solucion_global, self.mejor_valor_global

    # --- Procedimiento Creacion_hormigas_actividad() ---
    def Creacion_hormigas_actividad(self, num_hormigas):
        self.soluciones_iteracion = []
        for _ in range(num_hormigas):
            solucion = self.Nueva_actividad_hormiga()
            self.soluciones_iteracion.append(solucion)

    # --- Procedimiento Nueva_actividad_hormiga() ---
    def Nueva_actividad_hormiga(self):
        solucion    = np.zeros(self.n, dtype=np.int8)
        peso_actual = 0
        # Máscara booleana en lugar de lista de candidatos
        # Evita recrear la lista en cada paso
        candidatos  = np.ones(self.n, dtype=bool)

        while True:
            # Filtro vectorizado — sin loop de Python
            peso_restante = self.capacidad - peso_actual
            mascara = candidatos & (self.pesos <= peso_restante)

            if not mascara.any():
                break

            seleccionado = self.aplicacion_politica_decision_hormigas(mascara)

            solucion[seleccionado]   = 1
            peso_actual             += self.pesos[seleccionado]
            candidatos[seleccionado] = False

        return solucion

    # --- aplicacion_politica_decision_hormigas() ---
    def aplicacion_politica_decision_hormigas(self, mascara):
        # tau y eta vectorizados — sin loop de Python
        # Antes: for i in validos: tau = ..., eta = ...
        tau        = self.feromonas[mascara] ** self.alfa
        eta        = self.eta_base[mascara]          # ya precalculada
        atractivos = tau * eta

        suma = atractivos.sum()
        idx_validos = np.where(mascara)[0]

        if suma == 0:
            return np.random.choice(idx_validos)

        probs = atractivos / suma
        return np.random.choice(idx_validos, p=probs)

    # --- Procedimiento Evaporacion_feromona() ---
    def Evaporacion_feromona(self):
        # Vectorizado — antes era un for i in range(self.n)
        self.feromonas *= (1 - self.Rho)

    # --- Procedimiento Acciones_demonio() ---
    def Acciones_demonio(self):
        # Calcular todos los valores de la iteración de una sola vez
        # Antes: sum(sol[i] * self.valores[i] for i in range(self.n)) por cada sol
        soluciones_np  = np.array(self.soluciones_iteracion, dtype=np.int8)
        valores_iter   = soluciones_np.dot(self.valores)  # producto matricial vectorizado

        idx_mejor      = int(np.argmax(valores_iter))
        valor_mejor    = int(valores_iter[idx_mejor])

        if valor_mejor > self.mejor_valor_global:
            self.mejor_valor_global    = valor_mejor
            self.mejor_solucion_global = self.soluciones_iteracion[idx_mejor]

        # Refuerzo vectorizado — antes era un for i in range(self.n)
        if self.mejor_solucion_global is not None:
            mejor_np        = np.array(self.mejor_solucion_global, dtype=np.float64)
            self.feromonas += mejor_np * (self.q * self.mejor_valor_global / 100)


def leer_instancia_txt(nombre_archivo):
    """formato"""
    with open(nombre_archivo, 'r') as f:
        lineas = [l.strip() for l in f.readlines() if l.strip()]

    capacidad        = int(lineas[0])
    valor_optimo_ref = int(lineas[1])
    pesos            = [int(x) for x in lineas[2].replace(',', ' ').split()]
    valores          = [int(x) for x in lineas[3].replace(',', ' ').split()]

    return capacidad, pesos, valores, valor_optimo_ref


if __name__ == "__main__":
    archivo = "k1500.txt"

    try:
        cap_max, p, v, opt = leer_instancia_txt(archivo)

        inicio = time.time()

        colonia   = ACO_Mochila(p, v, cap_max)
        sol_final, val_final = colonia.resolver(iteraciones=100, num_hormigas=20)

        fin          = time.time()
        tiempo_total = fin - inicio

        print(f"Resultado para {archivo}:")
        print(f"Valor obtenido:          {val_final}")
        print(f"Valor óptimo referencia: {opt}")
        print(f"Diferencia:              {opt - val_final}")
        print(f"Tiempo de ejecución:     {tiempo_total:.2f} segundos")

    except FileNotFoundError:
        print(f"No se encontró este archivo {archivo}")