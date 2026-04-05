import random
import multiprocessing
import os
import time

# ─────────────────────────────────────────────
# Función de hormiga: corre en proceso separado
# (no puede ser método de clase para multiprocessing)
# Equivalente a procesoMostrador() en el proyecto C
# ─────────────────────────────────────────────
def _ejecutar_hormiga(args):
    """
    Construye la solución de UNA hormiga.
    Recibe todo el estado necesario como parámetro
    porque cada proceso tiene su propia memoria.
    """
    pesos, valores, capacidad, feromonas, alfa, beta, sem = args

    # sem_wait — bloquea si ya hay demasiadas hormigas activas
    # El valor del semáforo (max_hormigas_activas) es INDEPENDIENTE
    # del número de workers del pool, igual que en C tenías
    # sem_mostradores(5000), sem_cintas(500), sem_almacenamiento(250)
    # con distintos valores para cada recurso
    sem.acquire()

    n = len(pesos)
    solucion = [0] * n
    peso_actual = 0
    candidatos = list(range(n))

    while True:
        validos = [i for i in candidatos if peso_actual + pesos[i] <= capacidad]
        if not validos:
            break

        atractivos = []
        for i in validos:
            tau = feromonas[i] ** alfa
            eta = (valores[i] / pesos[i]) ** beta
            atractivos.append(tau * eta)

        suma = sum(atractivos)
        if suma == 0:
            seleccionado = random.choice(validos)
        else:
            probs = [a / suma for a in atractivos]
            seleccionado = random.choices(validos, weights=probs, k=1)[0]

        solucion[seleccionado] = 1
        peso_actual += pesos[seleccionado]
        candidatos.remove(seleccionado)

    # sem_post — libera el slot al terminar
    sem.release()
    return solucion


class ACO_Mochila:
    def __init__(self, pesos, valores, capacidad, alfa=1.0, beta=2.0, Rho=0.1, q=10):
        self.pesos = pesos
        self.valores = valores
        self.capacidad = capacidad
        self.n = len(pesos)
        self.alfa = alfa
        self.beta = beta
        self.Rho = Rho
        self.q = q
        self.feromonas = [1.0] * self.n
        self.mejor_solucion_global = None
        self.mejor_valor_global = 0

        # Workers del pool: 50% de núcleos disponibles
        # Cuántos procesos pueden EXISTIR al mismo tiempo
        self.num_workers = max(1, (os.cpu_count() or 4) // 2)

        # Límite del semáforo: cuántas hormigas pueden estar ACTIVAS a la vez
        # Es INDEPENDIENTE de num_workers, igual que en C los semáforos
        # tenían valores distintos al número de hilos del pool.
        # Acá lo fijamos en la mitad de los workers para reducir el estrés.
        # Podés ajustarlo: más bajo = menos calor, más lento
        #                  más alto = más calor, más rápido
        self.max_hormigas_activas = max(1, self.num_workers // 3)

        # Cada cuántas iteraciones se destruye y reinicia el pool
        # Equivalente a limpiarSemyMutex en el proyecto C
        self.limpiar_cada = 20

    # ─────────────────────────────────────────────
    # Equivalente al loop principal de main() en C:
    # procesar en lotes + pthread_join + limpieza periódica
    # ─────────────────────────────────────────────
    def resolver(self, iteraciones=50, num_hormigas=10):
        manager = multiprocessing.Manager()

        # Semáforo inicializado con max_hormigas_activas, NO con num_workers
        # Equivalente a sem_init(&sem_mostradores, 0, numMostradores) en C
        # donde numMostradores era un valor elegido para controlar la carga
        sem = manager.Semaphore(self.max_hormigas_activas)
        pool = multiprocessing.Pool(processes=self.num_workers)

        for i in range(iteraciones):

            # ── Lote de hormigas ──
            self.Creacion_hormigas_actividad(num_hormigas, pool, sem)

            self.Evaporacion_feromona()
            self.Acciones_demonio()

            print(f"\rPropagando colonia... Iteración {i+1}/{iteraciones} | "
                  f"Mejor Valor: {self.mejor_valor_global} | "
                  f"Workers: {self.num_workers} | "
                  f"Sem: {self.max_hormigas_activas}", end="")

            # Pausa entre lotes para que la CPU respire
            # Equivalente al usleep(50000) del proyecto C
            time.sleep(0.05)

            # ── Limpieza periódica del pool y semáforo ──
            # Equivalente al if(procesado % limpiarSemyMutex == 0) en C
            if (i + 1) % self.limpiar_cada == 0 and (i + 1) < iteraciones:
                print(f"\n[SISTEMA] Reiniciando pool en iteración {i+1}...")
                pool.close()
                pool.join()
                # Destruir y recrear — equivalente a sem_destroy + sem_init
                sem = manager.Semaphore(self.max_hormigas_activas)
                pool = multiprocessing.Pool(processes=self.num_workers)

        # Cierre final del pool (equivalente a free(vectorHilo))
        pool.close()
        pool.join()

        print("\n\nProceso completado.")
        return self.mejor_solucion_global, self.mejor_valor_global

    # ─────────────────────────────────────────────
    # Equivalente a Creacion_hormigas_actividad() en el original,
    # pero lanza todas las hormigas en paralelo con el pool
    # ─────────────────────────────────────────────
    def Creacion_hormigas_actividad(self, num_hormigas, pool, sem):
        feromonas_snapshot = list(self.feromonas)

        args_lote = [
            (self.pesos, self.valores, self.capacidad,
             feromonas_snapshot, self.alfa, self.beta, sem)
            for _ in range(num_hormigas)
        ]

        # pool.map lanza el lote y espera a que todas terminen
        # Equivalente a pthread_create x N + pthread_join x N
        self.soluciones_iteracion = pool.map(_ejecutar_hormiga, args_lote)

    # --- Procedimiento Evaporacion_feromona() --- (sin cambios)
    def Evaporacion_feromona(self):
        for i in range(self.n):
            self.feromonas[i] *= (1 - self.Rho)

    # --- Procedimiento Acciones_demonio() --- (sin cambios)
    def Acciones_demonio(self):
        for sol in self.soluciones_iteracion:
            valor_actual = sum(sol[i] * self.valores[i] for i in range(self.n))
            if valor_actual > self.mejor_valor_global:
                self.mejor_valor_global = valor_actual
                self.mejor_solucion_global = sol

        if self.mejor_solucion_global:
            for i in range(self.n):
                if self.mejor_solucion_global[i] == 1:
                    self.feromonas[i] += self.q * (self.mejor_valor_global / 100)


def leer_instancia_txt(nombre_archivo):
    """Lee el formato específico del profesor."""
    with open(nombre_archivo, 'r') as f:
        lineas = [l.strip() for l in f.readlines() if l.strip()]

    capacidad = int(lineas[0])
    valor_optimo_ref = int(lineas[1])
    pesos = [int(x) for x in lineas[2].replace(',', ' ').split()]
    valores = [int(x) for x in lineas[3].replace(',', ' ').split()]

    return capacidad, pesos, valores, valor_optimo_ref


# ─────────────────────────────────────────────
# IMPORTANTE: el if __name__ == "__main__" es OBLIGATORIO
# en Windows/macOS con multiprocessing para evitar
# que los procesos hijos re-ejecuten el script completo
# ─────────────────────────────────────────────
if __name__ == "__main__":
    archivo = "instancia_grande.txt"  # Cambia esto por el nombre de tu archivo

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
