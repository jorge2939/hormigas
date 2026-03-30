import random
import time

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

    # --- Procedimiento ACO_Meta_heyristic() --- [cite: 1]
    def resolver(self, iteraciones=50, num_hormigas=10):
        for _ in range(iteraciones):
            # Estructura_actividades [cite: 2]
            self.Creacion_hormigas_actividad(num_hormigas) # [cite: 3]
            self.Evaporacion_feromona()                   # [cite: 4]
            self.Acciones_demonio()                       # 
            # Fin_Estructura_actividades [cite: 6]
        
        return self.mejor_solucion_global, self.mejor_valor_global

    # --- Procedimiento creacion_hormiga_actividad() --- [cite: 10]
    def Creacion_hormigas_actividad(self, num_hormigas):
        self.soluciones_iteracion = []
        for _ in range(num_hormigas): # Mientras (solucion_disponible) [cite: 11]
            # Estructura_creacion_nueva_hormiga() [cite: 12]
            solucion = self.Nueva_actividad_hormiga() # [cite: 13]
            self.soluciones_iteracion.append(solucion)

    # --- Procedimiento Nueva_actividad_hormiga() --- [cite: 17]
    def Nueva_actividad_hormiga(self):
        # Inicializar_hormiga() y actualizar_memoria_hormiga() [cite: 18, 19]
        solucion = [0] * self.n
        peso_actual = 0
        candidatos = list(range(self.n))

        # Mientras (estado_actual != etiqueta_estado) [cite: 20]
        # En la mochila, el estado final es cuando ya no caben objetos.
        while True:
            # P = calculo_transicion_probabilidad() [cite: 22]
            validos = [i for i in candidatos if peso_actual + self.pesos[i] <= self.capacidad]
            
            if not validos: # condicion_problema [cite: 22]
                break

            # Siguiente_paso = aplicacion_politica_decision_hormigas() [cite: 23]
            seleccionado = self.aplicacion_politica_decision_hormigas(validos)
            
            # Mover_siguiente_estado() [cite: 24]
            solucion[seleccionado] = 1
            peso_actual += self.pesos[seleccionado]
            candidatos.remove(seleccionado)

        # Si (retraso_actualizacion_pheromona) [cite: 31]
        self.Evaluar_solucion(solucion) # [cite: 32]
        # Nota: El deposito se maneja en Acciones_demonio para ser elitista.
        
        # Muerte(); //echarle awa a la colmena [cite: 36]
        return solucion

    def aplicacion_politica_decision_hormigas(self, validos):
        atractivos = []
        for i in validos:
            tau = self.feromonas[i] ** self.alfa # Feromona
            eta = (self.valores[i] / self.pesos[i]) ** self.beta # Heurística
            atractivos.append(tau * eta)
        
        suma = sum(atractivos)
        if suma == 0:
            return random.choice(validos)
        
        probs = [a / suma for a in atractivos]
        return random.choices(validos, weights=probs, k=1)[0]

    def Evaporacion_feromona(self): # [cite: 4]
        for i in range(self.n):
            self.feromonas[i] *= (1 - self.Rho)

    def Acciones_demonio(self): # 
        # Buscamos la mejor de la iteración para actualizar la global
        for sol in self.soluciones_iteracion:
            valor_actual = sum(sol[i] * self.valores[i] for i in range(self.n))
            if valor_actual > self.mejor_valor_global:
                self.mejor_valor_global = valor_actual
                self.mejor_solucion_global = sol
        
        # Depositar_pheromona_visitados() [cite: 33]
        # Solo reforzamos los componentes de la mejor solución global (Elitismo)
        if self.mejor_solucion_global:
            for i in range(self.n):
                if self.mejor_solucion_global[i] == 1:
                    self.feromonas[i] += self.q * (self.mejor_valor_global / 100)

    def Evaluar_solucion(self, solucion): # [cite: 32]
        valor = sum(solucion[i] * self.valores[i] for i in range(self.n))
        return valor

# --- Ejecución ---
pesos_ej = [10, 20, 30, 40, 50, 60, 7, 8, 9, 11, 12, 13, 14, 15, 16]
valores_ej = [60, 100, 120, 150, 180, 200, 100, 120, 110, 125, 150, 155, 160, 165, 170]
capacidad_m = 100

instancia = ACO_Mochila(pesos_ej, valores_ej, capacidad_m)
mejor_s, mejor_v = instancia.resolver()

print(f"Mejor valor encontrado: {mejor_v}")