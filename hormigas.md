📄 Documentación: Algoritmo ACO para el Problema de la Mochila (0-1)
1. ¿De qué trata esto?

Este código usa la Optimización por Colonia de Hormigas (ACO) para resolver el problema de la mochila. Básicamente, tenemos un montón de objetos con un peso y un valor, y queremos meter los que más valgan en una mochila sin pasarnos del límite de peso.

Como es un problema difícil de resolver rápido (NP-Hard), usamos "hormigas" virtuales que van dejando un rastro de "feromona" en los objetos que parecen ser mejores opciones.

2. Parámetros del AlgoritmoPara que las hormigas no se vuelvan locas, usamos estas variables:

Alfa ($\alpha$): Qué tanto le importa a la hormiga la feromona (el rastro de otras).
Beta ($\beta$): Qué tanto le importa la conveniencia (relación valor/peso).
Rho ($\rho$): La tasa de evaporación. Si es muy alta, el rastro se borra rápido.
Q: Una constante para la intensidad de la feromona que se deposita.

3. Estructura de la Clase ACO_Mochila

A. El Constructor (__init__)
Aquí es donde preparamos todo: cargamos los datos del problema (pesos, valores, capacidad) e inicializamos el rastro de feromonas en $1.0$ para todos los objetos.

B. Ciclo Principal (resolver)Es el motor del código. Repite tres pasos durante $N$ iteraciones:Creación de hormigas: Manda a las hormigas a buscar una solución.Evaporación: El rastro de feromona disminuye un poco (para no quedarse estancados en una sola solución).Acciones de demonio: Aquí es donde el algoritmo se pone "pro". Buscamos la mejor hormiga de todas y reforzamos su rastro (elitismo).

C. Construcción de Solución (Nueva_actividad_hormiga)Cada hormiga empieza con una mochila vacía y va eligiendo objetos hasta que ya no cabe nada más.Política de decisión: Para elegir el siguiente objeto, la hormiga hace un cálculo de probabilidad:$$P_i = \frac{(\tau_i^\alpha) \cdot (\eta_i^\beta)}{\sum (\tau_j^\alpha \cdot \eta_j^\beta)}$$$\tau$ = Feromona.$\eta$ = Heurística (Valor / Peso).

D. Actualización de FeromonasEvaporación: self.feromonas[i] *= (1 - self.Rho).Depósito: Solo la mejor solución global recibe un "premio" de feromona para que las siguientes hormigas intenten imitarla.4. 

Ejemplo de UsoEn el código se define una lista de 15 objetos con pesos y valores variados y una mochila con capacidad de 100. Al correrlo, las hormigas colaboran para encontrar la combinación de objetos que maximice la ganancia sin romper la mochila.