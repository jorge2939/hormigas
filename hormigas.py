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

    # --- Procedimiento ACO_Meta_heyristic() --- 
    def resolver(self, iteraciones=50, num_hormigas=10):
        for i in range(iteraciones):
            # Estructura_actividades 
            self.Creacion_hormigas_actividad(num_hormigas) 
            self.Evaporacion_feromona()                  
            self.Acciones_demonio()                       
            # Fin_Estructura_actividades 
             # El \r vuelve al inicio de la línea, end="" evita el salto de línea
            print(f"\rPropagando colonia... Iteración {i+1}/{iteraciones} | Mejor Valor: {self.mejor_valor_global}", end="")

        print("\n\nProceso completado.") # Salto de línea final para que no se amontone
        return self.mejor_solucion_global, self.mejor_valor_global

    # --- Procedimiento creacion_hormiga_actividad() ----
    def Creacion_hormigas_actividad(self, num_hormigas):
        self.soluciones_iteracion = []
        for _ in range(num_hormigas): # Mientras (solucion_disponible) 
            # Estructura_creacion_nueva_hormiga() 
            solucion = self.Nueva_actividad_hormiga() 
            self.soluciones_iteracion.append(solucion)

    # --- Procedimiento Nueva_actividad_hormiga() 
    def Nueva_actividad_hormiga(self):
        # Inicializar_hormiga() y actualizar_memoria_hormiga()
        solucion = [0] * self.n
        peso_actual = 0
        candidatos = list(range(self.n))

        # Mientras (estado_actual != etiqueta_estado) 
        # En la mochila, el estado final es cuando ya no caben objetos.
        while True:
            # P = calculo_transicion_probabilidad() 
            validos = [i for i in candidatos if peso_actual + self.pesos[i] <= self.capacidad]
            
            if not validos: # condicion_problema 
                break

            # Siguiente_paso = aplicacion_politica_decision_hormigas() 
            seleccionado = self.aplicacion_politica_decision_hormigas(validos)
            
            # Mover_siguiente_estado()
            solucion[seleccionado] = 1
            peso_actual += self.pesos[seleccionado]
            candidatos.remove(seleccionado)

        # Muerte(); //echarle awa a la colmena 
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

    def Evaporacion_feromona(self): 
        for i in range(self.n):
            self.feromonas[i] *= (1 - self.Rho)

    def Acciones_demonio(self): 
        # Buscamos la mejor de la iteración para actualizar la global
        for sol in self.soluciones_iteracion:
            valor_actual = sum(sol[i] * self.valores[i] for i in range(self.n))
            if valor_actual > self.mejor_valor_global:
                self.mejor_valor_global = valor_actual
                self.mejor_solucion_global = sol
        
        # Depositar_pheromona_visitados() 
        # Solo reforzamos los componentes de la mejor solución global (Elitismo)
        if self.mejor_solucion_global:
            for i in range(self.n):
                if self.mejor_solucion_global[i] == 1:
                    self.feromonas[i] += self.q * (self.mejor_valor_global / 100)

def leer_instancia_txt(nombre_archivo):
    """formato"""
    with open(nombre_archivo, 'r') as f:
        lineas = [l.strip() for l in f.readlines() if l.strip()]

    capacidad = int(lineas[0])
    #valor optimo (el mas importante de todo el algoritmo)
    valor_optimo_ref = int(lineas[1])

    #se limpian los valores
    pesos = [int(x) for x in lineas [2].replace(',',' ').split()]
    valores = [int(x) for x in lineas[3].replace(',',' ').split()]
    return capacidad, pesos, valores, valor_optimo_ref

if __name__ == "__main__":
    archivo = "k10.txt"
        
    try:
        cap_max, p, v, opt = leer_instancia_txt(archivo)

        inicio = time.time()

        #inicializar y solucion
        colonia = ACO_Mochila(p, v, cap_max)
        sol_final, val_final = colonia.resolver(iteraciones = 100, num_hormigas = 20 )

        fin = time.time()
        tiempo_total = fin - inicio


        print(f"Resultado para {archivo}:")
        print(f"valor obtenido: {val_final}")
        print(f"valor optimo referencia: {opt}")
        print(f"diferencia {opt - val_final}")
        print(f"tiempo de ejecucion: {tiempo_total:.2f} segundos")


    except FileNotFoundError:
        print(f"no se encontro este archivo {archivo}")