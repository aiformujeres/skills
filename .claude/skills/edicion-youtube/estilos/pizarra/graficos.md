# Gráficos del estilo "pizarra": cómo van en el plan

Todo va en `<T>/plan.json`, en `"escenas"`. Modelo completo: `plan_ejemplo.json` (la muestra aprobada). Reglas de
cuándo abrir una pizarra: `estilo.md`. Para ver todos armados: `hoja_stills.py <T> hoja.jpg --comp Catalogo`
(ejemplos en `remotion/src/pizarra/catalogo.json`, ya en cuadros). Los ejemplos de flujo, barras y laterales son
los de la muestra aprobada; los demás muestran el formato (textos y tiempos de ejemplo, no copiarlos).

## Reglas comunes
- **Tiempos:** `"t"` y `"t_algo"` (`t_pulso`, `t_texto`, `t_autor`, `t_tachar`) en segundos del **crudo** o
  `"palabra~segundo"` (la palabra más cercana a ese segundo; más seguro que el número). armar.py los pasa a `f` /
  `f_algo` en cuadros de salida. Cada cosa entra en la palabra que la nombra.
- **Frases palabra por palabra** (remate, cita): `"frase"` + `"t"`. Las palabras tienen que ser las que dice: se
  alinean con la transcripción (la primera cerca de `t`, las demás en orden). Símbolos (`=`, `+`, `→`) entran 0,25 s
  antes de la palabra siguiente. `acento_desde`: índice (desde 0) de la primera palabra en acento.
- **Pulso:** `t_pulso` resalta algo que ya está cuando se lo vuelve a nombrar.
- **Medidas:** cada gráfico se acomoda solo al lugar libre y achica el texto hasta el mínimo de `estilo.md`. Si no
  entra, armar.py avisa con el texto y los px: acortar, no forzar.
- **Iconos** (`"icono"`): monedas, sube, baja, ciclo, check, cruz, reloj, idea, meta, persona, alerta, dinero,
  calendario, libro, barras.
- **Alto libre** (manda cuántos ítems entran): título de 2 líneas sin remate, ~600 px; con remate de 1 línea, ~490;
  con remate de 2 líneas, ~415; sin título, ~800.

## Escenas

**Pantalla completa**
```json
{"modo": "completa", "desde": 58.825, "zoom": [1.0, 1.04],
 "laterales": [{"texto": "10,000", "sub": "pesos", "t": 97.2}]}
```
- `desde`: solo hace falta en la primera. `zoom` [inicio, fin]: solo cuenta en la primera escena (empuje del
  arranque); en los demás planos manda `tema.json`.
- `hasta` (opcional): hasta cuándo quedan los laterales si después no viene una pizarra.

**Pizarra**
```json
{"modo": "pizarra", "desde": 62.38, "hasta": 85.886, "extra_s": 1.35,
 "kicker": "Qué es y cómo funciona", "titulo": ["¿Qué es el interés", "compuesto?"],
 "grafico": {"tipo": "flujo", "...": "..."},
 "remate": {"frase": "= intereses sobre los intereses previos", "t": 82.42, "acento_desde": 3}}
```
- `desde` / `hasta`: segundos del crudo o `"palabra~seg"`. Sin `hasta`, sigue hasta el final. Se pegan a un salto
  cercano para taparlo con la transición.
- `extra_s`: alarga la pizarra (para que el remate quede quieto 1,5 s).
- `kicker`: 2 a 5 palabras. `titulo`: 1 o 2 líneas (lista de strings), cada una de hasta ~22 caracteres.
- `encabezado: "laterales"`: recibe arriba los laterales de la pantalla completa anterior (ahí no va título).
- `seguida: true`: arranca donde termina la pizarra anterior (no lleva `desde`) y la cámara no se mueve. Para dos
  ideas pegadas en el audio, cuando no hay 2 s de pantalla completa entre las dos.
  ```json
  {"modo": "pizarra", "seguida": true, "hasta": 202.302, "kicker": "Por eso", "titulo": ["Cómo aprovecharlo"],
   "grafico": {"tipo": "lista", "...": "..."}}
  ```
- `remate`: máximo 2 líneas (~8 palabras).

## Qué gráfico usar

| tipo | para | ítems |
|---|---|---|
| `flujo` | proceso o ciclo | 2-3 en fila, 4-6 en columna |
| `barras` | valores por periodo que crecen o se apilan | 2-6 periodos |
| `numero` | un número que impacta | 1 |
| `fichas` | datos que se usan juntos, dentro de la pizarra | 2-4 |
| `lista` | consejos, requisitos, errores | 2-6 |
| `comparacion` | A contra B | 2 lados, 1-3 ítems por lado |
| `cita` | frase para recordar | 1 frase |
| laterales | datos chicos con la persona en pantalla completa | 1-3 |

---

## flujo
**Cuándo:** un proceso en pasos o un ciclo ("invertís, rinde, reinvertís").
```json
{"tipo": "flujo",
 "pasos": [
   {"titulo": "Invertir", "sub": "la capital", "icono": "monedas", "t": 67.28, "t_pulso": 71.98},
   {"titulo": "Rendimiento", "sub": "en un periodo", "icono": "sube", "t": 69.9},
   {"titulo": "Reinvertir", "sub": "capital + rendimiento", "icono": "ciclo", "t": 76.24}],
 "grupo": {"desde": 0, "hasta": 1, "texto": "capital + rendimiento", "t": 74.52},
 "vuelta": {"texto": "y vuelve a generar intereses", "t": 79.52}}
```
- `disposicion`: `"fila"` (por defecto con 2-3 pasos) o `"columna"` (por defecto con 4 o más).
- `grupo` (solo en fila): llave bajo los pasos `desde`..`hasta` (índices desde 0) con una píldora y flecha al paso
  siguiente. `vuelta` (solo en fila): flecha del último al primero, para un ciclo.
- **Límites:** fila, máximo 3 pasos (con 4, armar.py pide columna). Título de una palabra (con 3 pasos, ~11 letras);
  sub hasta 2 líneas cortas (~25 caracteres). Columna, hasta 6 pasos (5 con remate); título ~25 caracteres, sub ~30.

## barras
**Cuándo:** valores por periodo que crecen o se apilan (capital + rendimiento, ventas por mes). Solo los periodos y
valores que se dicen.
```json
{"tipo": "barras", "periodos": 5, "etiqueta_periodo": "Año", "max": 12100,
 "leyenda": {"base": "capital", "extra": "rendimiento", "arrastre": "rendimiento previo"},
 "pasos": [
   {"tipo": "foco", "periodo": 1, "t": 110.16},
   {"tipo": "base", "periodo": 1, "valor": 10000, "t": 113.82},
   {"tipo": "tasa", "periodo": 1, "texto": "10%", "t": 118.16},
   {"tipo": "extra", "periodo": 1, "valor": 1000, "t": 119.68},
   {"tipo": "pulso", "periodo": 1, "parte": "base", "t": 122.16},
   {"tipo": "total", "periodo": 1, "valor": 11000, "t": 125.44},
   {"tipo": "tachado", "periodo": 2, "texto": "10,000", "t": 129.6},
   {"tipo": "base", "periodo": 2, "valor": 10000, "arrastre": 1000, "etiqueta": "11,000", "t": 131.44},
   {"tipo": "llave", "periodo": 2, "texto": "10% sobre 11,000", "t": 140.78}]}
```
- `periodos` y `max` (el valor más alto que se va a mostrar: fija la escala). Rótulos: `etiqueta_periodo` ("Año" da
  "AÑO 1", "AÑO 2"...) o `etiquetas` (lista, uno por periodo). `prefijo` / `sufijo` para los números ("$", "%").
- `leyenda` (opcional): cada rótulo aparece cuando aparece su parte.
- Pasos:
  - `foco`: resalta el periodo (se apaga en el foco siguiente).
  - `base`: crece contando hasta `valor`. `arrastre`: parte que viene del periodo anterior (va arriba, en acento
    suave). `etiqueta`: el número que se muestra si no es la suma.
  - `tasa`: píldora con `texto` sobre la barra; se va cuando entra el extra.
  - `extra`: segmento en acento con "+valor".
  - `total`: número arriba de la barra.
  - `tachado`: valor fantasma tachado (lo que ya no es); se va cuando crece la base de ese periodo.
  - `llave`: sobre qué base se aplica, con `texto`.
  - `pulso`: resalta `"parte": "base"` o `"extra"`.
- **Regla de la llave:** la píldora va del lado sin barra. Si los dos periodos vecinos ya tienen barra, la tapa: usar
  la llave cuando el periodo de al lado sigue vacío (armar.py avisa).
- **Límites:** hasta 6 periodos (probado con 5). El número de cada barra tiene que entrar en su ancho (armar.py lo
  mide).

## numero
**Cuándo:** un solo número que impacta ("16,105 pesos", "3 de cada 4"), con una línea de contexto.
```json
{"tipo": "numero", "valor": 16105, "prefijo": "$", "t": 131.2,
 "texto": "es lo que valen 10,000 después de 5 años al 10%", "t_texto": 133.0}
```
- `desde` (de dónde arranca a contar, 0), `sufijo`, `decimales`, `dur_s` (cuánto tarda en contar, 1,1), `t_pulso`.
- **Límites:** el número con prefijo y sufijo, ~8 caracteres a tamaño pleno (mínimo 120 px). `texto`: hasta 2 líneas
  (~70 caracteres).

## fichas
**Cuándo:** 2 a 4 datos que se van a usar juntos, dentro de una pizarra (si son pocos y sueltos con la persona en
pantalla completa, son laterales).
```json
{"tipo": "fichas", "items": [
  {"texto": "10,000", "sub": "pesos", "t": 97.2},
  {"texto": "5", "sub": "años", "t": 100.04},
  {"texto": "10%", "sub": "de rendimiento anual", "t": 106.14, "t_pulso": 118.1}]}
```
- **Límites:** 2 a 4 (con 4 van en 2 x 2). `texto`: un número o una palabra (con 3 fichas, ~6 caracteres: "10,000"
  entra). `sub`: 1 a 3 palabras.

## lista
**Cuándo:** consejos, requisitos, pasos sin flecha, errores.
```json
{"tipo": "lista", "marca": "check", "items": [
  {"texto": "Invertir a largo plazo", "sub": "cinco años o más", "t": "largo~201.3"},
  {"texto": "Empezar lo antes posible", "t": "antes~207.8"}]}
```
- `t_sub`: el sub entra con su palabra (si no, entra con el ítem). Útil cuando el sub se dice 1 o 2 s después.
- `marca`: `"numeros"` (por defecto), `"check"` o `"puntos"`. `foco: true`: los anteriores se apagan cuando entra uno
  nuevo. `t_tachar`: tacha un ítem (algo que no va).
- **Límites:** `texto` en una línea, ~30 caracteres; `sub` ~35. Sin sub, hasta 6 ítems (5 con remate). Con sub, hasta
  4 (3 con remate). armar.py avisa si quedan apretados.

## comparacion
**Cuándo:** A contra B (simple contra compuesto, antes y después, lo que hace la mayoría y lo que conviene).
```json
{"tipo": "comparacion",
 "a": {"titulo": "Interés simple", "sub": "solo sobre la capital", "icono": "barras", "t": 176.4,
       "items": [{"texto": "Crece en línea recta", "t": 181.2}]},
 "b": {"titulo": "Interés compuesto", "sub": "capital + intereses", "icono": "sube", "t": 184.9,
       "items": [{"texto": "Crece exponencialmente", "t": "exponencialmente~192"}]},
 "ganador": {"lado": "b", "t": "exponencialmente~192", "texto": "gana"}}
```
- Cada lado: `titulo`, `sub`, `t_sub` (el sub entra con su palabra), `icono`, `t`, `t_pulso`, `items`. `ganador` (opcional): borde y sello en acento de ese
  lado, el otro se apaga.
- **Límites:** título de cada lado 1 o 2 palabras; ítems de ~25 caracteres (hasta 2 líneas). Ítems por lado: hasta 3
  sin remate, 2 con remate de 1 línea, 1 con remate de 2 líneas.

## cita
**Cuándo:** una frase para recordar, dicha por el presentador o citada por él. Grande, palabra por palabra.
```json
{"tipo": "cita", "frase": "el interés compuesto es la fuerza más poderosa del universo", "t": "interés~212.4",
 "acento_desde": 5, "autor": "Frase atribuida a Albert Einstein", "t_autor": 216.0}
```
- Va con kicker y sin título (le quita lugar). `autor` solo si lo dice o es el presentador.
- **Límites:** hasta 4 líneas a 68 px, unas 12 palabras. armar.py avisa si no entra.

## laterales
**Cuándo:** 1 a 3 datos chicos (monto, plazo, porcentaje) mientras la persona sigue en pantalla completa. Van en la
escena `completa`, no en `grafico`.
```json
{"modo": "completa", "laterales": [
  {"texto": "10,000", "sub": "pesos", "t": 97.2},
  {"texto": "5", "sub": "años", "t": 100.04},
  {"texto": "10%", "sub": "de rendimiento", "t": 106.14}]}
```
- Si la pizarra siguiente tiene `"encabezado": "laterales"`, viajan a su fila de arriba (primero a la derecha, después
  suben) y pierden la tarjeta. Si no, se van antes de que se mueva la cámara (o en el `hasta` de la escena).
- **Límites:** hasta 3 (en columna no entran más). `texto`: número o palabra corta; `sub`: 1 a 3 palabras. Cada uno
  entra al menos 0,5 s antes de irse. Si viajan, la fila de arriba tiene que entrar en 1054 px (armar.py la mide).

---

## Sumar un gráfico
Componente nuevo en `remotion/src/pizarra/`, su línea en `GRAFICOS` de `Pizarra.tsx`, su ejemplo en
`catalogo.json`, su ficha acá y su chequeo de medidas en `armar.py` (sección MEDIDAS y la lista de tipos conocidos).
