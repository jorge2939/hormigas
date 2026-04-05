import random

def generar_instancia_mochila(nombre_archivo, n_objetos, capacidad_max):
    # 1. Definimos un valor óptimo estimado (solo como referencia)
    # En una instancia aleatoria no sabemos el real, así que ponemos un estimado
    valor_optimo_referencia = n_objetos * 50 
    
    # 2. Generamos pesos y valores aleatorios
    # Pesos entre 1 y 100, Valores entre 10 y 500
    pesos = [random.randint(1, 100) for _ in range(n_objetos)]
    valores = [random.randint(10, 500) for _ in range(n_objetos)]
    
    # 3. Escritura del archivo con el formato requerido
    with open(nombre_archivo, 'w') as f:
        # Primera línea: peso máximo (capacidad)
        f.write(f"{capacidad_max}\n")
        
        # Segunda línea: valor óptimo (referencia)
        f.write(f"{valor_optimo_referencia}\n")
        
        # Tercera línea: pesos separados por coma
        f.write(", ".join(map(str, pesos)) + "\n")
        
        # Cuarta línea: valores separados por coma
        f.write(", ".join(map(str, valores)) + "\n")

    print(f"Archivo '{nombre_archivo}' generado con {n_objetos} objetos.")

# --- Configuración para tus pruebas ---
# Para probar el "estrés" de los 1500 datos:
generar_instancia_mochila("instancia_grande.txt", n_objetos=6000, capacidad_max=20000)

# Para una prueba rápida de auditoría:
#generar_instancia_mochila("instancia_test.txt", n_objetos=50, capacidad_max=500)