# Vueltas del 06 del cliente en estilo Gael (03-04/10/26)

Proyecto: `~/Claude-bases/2026-10-03 analisis edicion Gael Troncoso/prueba/`. Bucle: `control/BUCLE.md`.
Estado: `trabajo/ESTADO.md`.

| Vuelta | Qué era | Veredicto de Leandro | Lección |
|---|---|---|---|
| v1-v2 (primeros 20 s) | Sistema 2D: texto con cajas, viajes en paneo plano, brillo general | v2: "demasiada luz", "él usa efectos distintos, más profesionales" | Brillo SOLO en lo que suena y en un punto caliente; el resto en penumbra |
| v3 (20 s) | Sin brillo general, viñeta fuerte, chispas, cursor, doble imagen | "Mejoró bastante" pero **1 de 10** contra Gael (nosotros nos habíamos dado 7,5) | No autocalificarse. Las cajas con palabras no son el estilo: hacen falta objetos reales en 3D |
| E5 sola (4,7 s) | Método nuevo: una escena llevada a 10. Hoja de guion que se tipea, línea de tiempo con navaja, panel con cursor, todo en CSS 3D sobre piso de grilla, unido en ESTRATEGIA | "**Esto es increíble, realmente increíble. Hacelo**" | Primero una escena al nivel, después el resto con el mismo kit |
| v4 entero (50,2 s) | Las 14 escenas armadas en paralelo por 6 agentes en clones, con corte seco y barrido de 5+5 | "Está buenísimo pero parece todo **super acelerado** más que algo fluido" | Sobraban picos (cortes, destellos, sacudones, rebotes), no velocidad. Ver `fluidez.md` |
| v5 fluido | Paso continuo entre escenas (`VideoEntero`), kit suavizado, sonidos raleados | "**Perfecto**" (04/10/26) | Es el estado de esta skill |

## Lo que se probó y no va
- **Barridos largos en el corte** (1250 px): quedaban 3-4 cuadros vacíos por corte. Con 400/520 px se arregló, y después
  `VideoEntero` reemplazó el corte.
- **Escenas que arrancan oscuras** (E4, E7, E10 y E14 en v4): con `VideoEntero` se ven al lado de la anterior y el
  vacío se nota más. El primer cuadro tiene que estar armado.
- **Rebote en las llegadas, sacudón completo y destellos cortos**: cada uno suma un pico, y todo junto da "acelerado".
- **239 sonidos** (uno por cada micro-acción): también sumaban al "acelerado". Con 146 quedó bien.
- **Cambiar guion o voz**: rechazado. La voz aprobada no se toca, ni se acelera.
