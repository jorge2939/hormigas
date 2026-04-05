"""
Algoritmo de la colonia de hormiga(aco)
para resolver el problema de la mochila.
"""

# Librerias
import random

# Definición de la clase.

class ACO_Mochila:
# inicializador de las hormigas.
    def __init__(self, pesos, valores, capacidad, alfa=1.0, beta=2.0, Rho = 0.1, q = 10):

        self.pesos = pesos
        self.valores = valores
        self.capacidad = capacidad
        self.n = len(pesos)

        # Parametros metaeuristicos.
        self.alfa = alfa# Importancia de feromonas.
        self.beta = beta# Importancia heuristica.
        self.Rho= Rho# Evaporación.
        self.q = q# Intensidad del deposito.

        # Feromonas iniciales.
        self.feromonas = [1.0] * self.n

# Heuristica valor / peso.
    def _heuristica(self, i):
    
        return self.valores[i] / self.pesos[i]

# Construcción de solución.
    def _construir_solucion(self):

        solucion = [0] * self.n
        peso_actual = 0

        indices = list(range(self.n))

        while indices:
            candidatos_validos = []
            atractivos = []

            for i in indices:
                if peso_actual + self.pesos[i] <= self.capacidad:
                    candidatos_validos.append(i)

            if not candidatos_validos:
                break

        # Calculo de actrativos .

            for i in candidatos_validos:
                tau = self.feromonas[i] ** self.alfa
                eta = self._heuristica(i) ** self.beta

                atractivos.append(tau * eta)

            suma = sum(atractivos)

            if suma == 0:
                seleccionado = random.choice(candidatos_validos)
            else:
                probs = [a / suma for a in atractivos]                                                
                seleccionado = random.choices(candidatos_validos, weights = probs, k = 1)[0]
            solucion[seleccionado] = 1
            peso_actual += self.pesos[seleccionado]
                                
            indices.remove(seleccionado)

        return solucion
                
                # Evaluar.
    def _evaluar(self, solucion):
        valor = sum(solucion[i] * self.valores[i] for i in range(self.n))
        peso = sum(solucion[i] * self.pesos[i] for i in range(self.n))

        return valor, peso

    # ... (resto del código anterior igual)

    # Resolver con ACO.
    def resolver(self, iteraciones = 50, num_hormigas = 10):
        mejor_solucion_global = None 
        mejor_valor_global = 0

        for _ in range(iteraciones):
            soluciones = []

            # Cada hormiga construye solución.
            for _ in range(num_hormigas):
                solucion = self._construir_solucion()
                valor, _ = self._evaluar(solucion)
                soluciones.append((solucion, valor))

            # Mejor solución de la iteración.
            mejor_solucion_iteracion, mejor_valor_iteracion = max(soluciones, key = lambda x: x[1])

            if mejor_valor_iteracion > mejor_valor_global:
                mejor_valor_global = mejor_valor_iteracion
                mejor_solucion_global = mejor_solucion_iteracion
        
            # --- FASE DE ACTUALIZACIÓN DE FEROMONAS ---
            
            # 1. Evaporación (Se aplica a todos los objetos)
            for i in range(self.n):
                self.feromonas[i] *= (1 - self.Rho)

            # 2. Depósito elitista (CORREGIDO: Ahora dentro del bucle de iteraciones)
            # Reforzamos los objetos que forman parte de la mejor solución encontrada hasta ahora.
            for i in range(self.n):
                if mejor_solucion_global[i] == 1:
                    # Aplicamos la fórmula del pseudocódigo: Depositar_pheromona_visitado() [cite: 26, 33]
                    self.feromonas[i] += self.q * (mejor_valor_global / 100) # Normalizado para no saturar

        return mejor_solucion_global, mejor_valor_global

# ... (datos de ejemplo y ejecución igual)

    # Datos del problema: (se puede modificar)
pesos_ejemplo = [10, 20, 30, 40, 50, 60,7,8,9,11,12,13,14,15,16]
valores_ejemplo = [60, 100, 120, 150, 180, 200,100,120,110,125,150,155,160,165,170]

capacidad_max = 100

instancia = ACO_Mochila(pesos_ejemplo, valores_ejemplo, capacidad_max)
sol, val = instancia.resolver(iteraciones=50, num_hormigas = 10)

print(f"mejor valor encontrado: : {val}")
print(f"Objetos selecionados: {sol}")
