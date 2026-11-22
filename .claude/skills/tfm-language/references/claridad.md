# Claridad: lista de comprobación

Esta lista concreta la regla 2 («Simplicidad y claridad»). Sale de las
correcciones que el autor hizo al revisar la metodología y los resultados
(noviembre de 2026), y cada punto lleva un ejemplo real del trabajo. No es
una regla de voz ni de verbos de cita: solo recoge lo que hace que una frase
cueste de seguir o pueda leerse mal.

Al revisar un párrafo, pasa por los diez puntos. Al proponer un cambio,
explica cuál de ellos falla, no solo que «suena raro».

## 1. Explicar el porqué, no solo el qué

Si una frase afirma algo que el lector no puede deducir, da el motivo en la
misma frase o en la siguiente.

- Antes: «Sí podrían pesar más en los primeros periodos, los de menor
  cobertura».
- Después: «El efecto es mayor en los primeros periodos, porque faltan más
  miembros (@tbl-eda-cobertura)».
- Antes: «Con menos cobertura se abren menos posiciones y se pagan menos
  costes, y por eso la elección no usa el Sharpe neto».
- Después: «La diferencia se debe a los costes, no a la calidad de las
  predicciones: cada posición paga un coste, y cuanto menor es la cobertura,
  menos posiciones se abren. Elegir por el Sharpe neto premiaría, por tanto,
  operar poco aunque no se prediga mejor».

## 2. Definir o recordar los términos al usarlos

Un término definido muchas páginas antes se recuerda en una frase corta
cuando vuelve a ser central. Un término que no se ha definido en ninguna
parte se define al usarlo. La jerga técnica que no aporta se sustituye por
lo que significa.

- Recordar: «$k_{\uparrow} = k_{\downarrow} = k$, donde $k$ es el número de
  volatilidades que debe moverse el precio para tocar una barrera».
- Presentar antes de usar: «…con un experimento piloto antes del experimento
  completo, que entrena todas las configuraciones en los 31 periodos».
- Definir lo que no se había definido: «*bootstrap* de las configuraciones:
  se vuelve a calcular la τ en 10.000 muestras…».
- Explicar un recuento: «las seis combinaciones de tendencia y volatilidad
  (dos tendencias por tres niveles)», no «los seis cruces».
- Jerga sustituida: «compara con el cero y no con la mediana transversal» →
  «indica si la rentabilidad del valor es positiva, y no si supera la mediana
  de las rentabilidades de todos los valores en esa sesión»; «el truncamiento
  es de 4 retardos» → «incluye las correlaciones entre días separados hasta
  4 sesiones»; «puede ser del orden de las diferencias entre métodos» →
  «puede alterar el resultado tanto como cambiar de método».

## 3. Una idea por frase

Si una frase encadena causa, consecuencia, incisos y comparación, se parte.
Señales de alarma: «aunque… mientras que…», un punto y coma que une dos ideas
sin relación, «; pero», dos puntos seguidos de otra explicación con dos
puntos.

- Antes: «…todas tienen un Sharpe neto positivo, aunque el de G3 se queda en
  0,03, mientras que con el 1 % solo L0 lo mantiene positivo».
- Después: «…todas tienen un Sharpe neto positivo, aunque el de G3 se queda
  en 0,03. Con el 1 %, en cambio, solo L0 lo mantiene positivo».
- Antes: «…para que todos los contrastes midan lo mismo; el riesgo selectivo
  de cada vía se describe con la curva riesgo-cobertura».
- Después: dos frases separadas.

## 4. Orden lógico

Primero lo que se hace o se observa, después su consecuencia, y la frase de
cierre al final. No se añade nada con «Además» detrás de la conclusión: si
hace falta, se sube.

- En el análisis de sensibilidad, el coste de equilibrio iba después de «Así,
  el análisis mide cuánto coste admite cada configuración», como algo
  olvidado. Se subió junto a los niveles de coste, y la frase de cierre quedó
  al final.
- En la definición de la referencia de mercado, primero lo que significa
  («comprar a partes iguales todas las acciones del universo») y después la
  fórmula («Es la regla de la @eq-cartera con todas las observaciones
  compradas»).

## 5. Ambigüedades

- **Palabras con dos sentidos en el trabajo.** «Las pruebas» puede leerse
  como «los ensayos»: se escribe «los periodos de prueba». «Semilla» es el
  valor (0, 1, 2…) y «número de semillas», cuántos entrenamientos se hacen
  de cada configuración; se deja dicho una vez.
- **Ejes mezclados.** «Afectan por igual a todas las configuraciones» seguido
  de «sí podrían pesar más en los primeros periodos» parece una
  contradicción, porque «por igual» se refiere a las configuraciones y no a
  los periodos. Se separan los dos ejes.
- **Antecedentes poco claros.** «Es también la divergencia de H6» → «Estas
  cinco configuraciones explican también la divergencia de H6»; «las
  funciones que comparten» → «las funciones que comparten los *notebooks*»;
  «la fracción de observaciones en que el modelo opera cuya dirección…» →
  «entre las observaciones en que el modelo abre posición, la fracción en
  que la dirección de la posición…».
- **Verbos que no encajan con la cifra.** «Supera en 0,00» o «se separan en
  −0,18» → «la diferencia es de…».

## 6. Cifras exactas

- Se citan con los mismos decimales que la tabla incrustada: «0,298», no
  «0,30», si la tabla da tres decimales; «746 horas», no «unas 750».
- Un rango mínimo–máximo no son los extremos de un tramo. «Pasar de
  $c = 0{,}5$ a $c = 0{,}9$… va de 4,70 a 4,94» sugiere que 0,5 da 4,70, y
  es al revés; se escribe «entre $c = 0{,}5$ y $c = 0{,}9$… no baja de 4,70
  ni supera 4,94».
- Una proporción tiene que valer para todas las métricas a las que se aplica.
  «Unas cinco veces menores» valía para el Sharpe (5,5) pero no para el MCC
  (4,4); se dan las parejas de cifras sin proporción.
- Antes de proponer una frase con cifras, compruébalas contra la salida de
  la tabla o figura en el *notebook*.

## 7. Repeticiones cercanas

La misma palabra o el mismo conector en frases contiguas se nota. Casos
corregidos: «periodos de prueba» dos veces seguidas (→ «los divide»), «no
baja… no baja», «de modo que… de modo que», dos frases seguidas que empiezan
por «Es», «por lo que, por construcción», «con… con», y una cita repetida en
dos frases seguidas («Se diferencia de @fischer2018deep… como en
@fischer2018deep»).

## 8. Muletillas sin contenido

Se quitan las fórmulas que anuncian una advertencia sin darla: «Conviene
tener en cuenta que», «Hay que tener en cuenta, además, que», «debe leerse
con cuidado». Lo que importa es la advertencia en sí.

## 9. Nombres omitidos

Un adjetivo sin su nombre obliga a buscar el referente: «la elegida» → «la
candidata elegida»; «la minoritaria» → «la clase minoritaria».

## 10. Nada de formato de código en la prosa

Las comillas invertidas imprimen en fuente monoespaciada. En la prosa no se
usan para términos estadísticos ni de otro tipo: «p-valor», no
`` `p-valor` ``.
