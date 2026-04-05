import random
import time

class ACO_Mochila:
    def __init__(self, pesos, valores, capacidad, alfa=1.0, beta=2.0, Rho=0.1, q=10):
        self.pesos = pesos # [cite: 86]
        self.valores = valores # [cite: 86]
        self.capacidad = capacidad
        self.n = len(pesos)
        self.alfa = alfa
        self.beta = beta
        self.Rho = Rho
        self.q = q
        self.feromonas = [1.0] * self.n # [cite: 89]
        self.mejor_solucion_global = None # [cite: 92]
        self.mejor_valor_global = 0

    # --- Procedimiento ACO_Meta_heuristic() --- [cite: 72]
    # --- Procedimiento ACO_Meta_heuristic() ---
    def resolver(self, iteraciones=50, num_hormigas=10):
        for i in range(iteraciones):
            # Estructura_actividades
            self.Creacion_hormigas_actividad(num_hormigas) 
            self.Evaporacion_feromona()                   
            self.Acciones_demonio()                       
            
            # El \r vuelve al inicio de la línea, end="" evita el salto de línea
            print(f"\rPropagando colonia... Iteración {i+1}/{iteraciones} | Mejor Valor: {self.mejor_valor_global}", end="")
        
        print("\n\nProceso completado.") # Salto de línea final para que no se amontone
        return self.mejor_solucion_global, self.mejor_valor_global
    # --- Procedimiento Creacion_hormigas_actividad() --- [cite: 106]
    def Creacion_hormigas_actividad(self, num_hormigas):
        self.soluciones_iteracion = [] # [cite: 107]
        for _ in range(num_hormigas): 
            # Estructura_creacion_nueva_hormiga() [cite: 109]
            solucion = self.Nueva_actividad_hormiga() # [cite: 111]
            self.soluciones_iteracion.append(solucion) # [cite: 113]

    # --- Procedimiento Nueva_actividad_hormiga() --- [cite: 111]
    def Nueva_actividad_hormiga(self):
        solucion = [0] * self.n # [cite: 95]
        peso_actual = 0
        candidatos = list(range(self.n))

        while True:
            # A = candidatos_validos (Gestión por descarte) [cite: 98, 147]
            validos = [i for i in candidatos if peso_actual + self.pesos[i] <= self.capacidad]
            
            if not validos:
                break

            # Siguiente_paso = aplicacion_politica_decision_hormigas()
            seleccionado = self.aplicacion_politica_decision_hormigas(validos)
            
            # Mover_siguiente_estado()
            solucion[seleccionado] = 1
            peso_actual += self.pesos[seleccionado]
            candidatos.remove(seleccionado)

        return solucion

    def aplicacion_politica_decision_hormigas(self, validos):
        # P = calculo_transicion_probabilidad [cite: 101]
        atractivos = []
        for i in validos:
            tau = self.feromonas[i] ** self.alfa # [cite: 91]
            eta = (self.valores[i] / self.pesos[i]) ** self.beta # Heurística
            atractivos.append(tau * eta)
        
        suma = sum(atractivos)
        if suma == 0:
            return random.choice(validos)
        
        probs = [a / suma for a in atractivos]
        return random.choices(validos, weights=probs, k=1)[0]

    # --- Procedimiento Evaporacion_feromona() --- [cite: 117]
    def Evaporacion_feromona(self):
        for i in range(self.n):
            # Aplicación del factor de persistencia (1 - rho) [cite: 120]
            self.feromonas[i] *= (1 - self.Rho) # [cite: 122]

    # --- Procedimiento Acciones_demonio() --- [cite: 127]
    def Acciones_demonio(self):
        # 1. Identificar la mejor de la iteración [cite: 128]
        for sol in self.soluciones_iteracion:
            valor_actual = sum(sol[i] * self.valores[i] for i in range(self.n))
            
            # 2. Actualizar la memoria global [cite: 130]
            if valor_actual > self.mejor_valor_global:
                self.mejor_valor_global = valor_actual
                self.mejor_solucion_global = sol # [cite: 132]
        
        # 3. Depositar_pheromona_visitados (Elitismo) [cite: 135]
        if self.mejor_solucion_global:
            for i in range(self.n):
                if self.mejor_solucion_global[i] == 1: # [cite: 138]
                    # Refuerzo según intensidad 'q' y calidad [cite: 140]
                    self.feromonas[i] += self.q * (self.mejor_valor_global / 100)

def leer_instancia_txt(nombre_archivo):
    """Lee el formato específico del profesor."""
    with open(nombre_archivo, 'r') as f:
        lineas = [l.strip() for l in f.readlines() if l.strip()]
    
    capacidad = int(lineas[0])
    # El valor óptimo (línea 1) se lee para referencia pero no se usa en el proceso
    valor_optimo_ref = int(lineas[1])
    
    # Se limpian las comas y se convierte a lista de enteros
    pesos = [int(x) for x in lineas[2].replace(',', ' ').split()]
    valores = [int(x) for x in lineas[3].replace(',', ' ').split()]
    
    return capacidad, pesos, valores, valor_optimo_ref

# --- Bloque de ejecución ---
if __name__ == "__main__":
    archivo = "k1500.txt" # Cambia esto por el nombre de tu archivo
    
    try:
        cap_max, p, v, opt = leer_instancia_txt(archivo)
        
        inicio = time.time()

        # Inicializar y resolver
        colonia = ACO_Mochila(p, v, cap_max)
        sol_final, val_final = colonia.resolver(iteraciones=100, num_hormigas=20)

        fin = time.time()
        tiempo_total = fin - inicio


        print(f"Resultados para {archivo}:")
        print(f"Valor obtenido: {val_final}")
        print(f"Valor óptimo referencia: {opt}")
        print(f"Diferencia: {opt - val_final}")
        print(f"Tiempo de ejecución: {tiempo_total:.2f} segundos")
        
    except FileNotFoundError:
        print(f"No se encontró el archivo {archivo}")