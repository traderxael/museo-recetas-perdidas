# Informes académicos · Herramientas antiguas que podemos recrear

Esta carpeta reúne **siete informes académicos** de nivel intermedio (con notas expertas y aparato de fuentes verificables) sobre herramientas y artefactos antiguos cuya función está documentada en el registro arqueológico o textual y que resultan pertinentes hoy para la ingeniería sostenible, la educación y la historia de la tecnología.

Cada informe acompaña a una **recreación 3D paramétrica** construida en [Build123d](https://github.com/gumyr/build123d) (en `models/tools/<id>.glb`) y a una ficha interactiva en el museo web (`data/tools.json`).

## Índice comparativo

| Pieza | Cultura | Cronología orientativa | Evidencia principal | Utilidad actual | Dificultad de recreación física | Certeza global | Informe |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Groma romana** | Roma | s. I d.C. (hallazgo de Pompeya, 79 d.C.) | Piezas metálicas de la *Officina di Vero*, Pompeya (I.6.3); MANN Nápoles | Principios de replanteo ortogonal y didáctica topográfica | Media (carpintería + herrajes de bronce/hierro) | Media–alta (función alta; montaje exacto debatido) | [roman-groma.md](roman-groma.md) |
| **Tornillo de Arquímedes** | Roma (origen helenístico) | s. III a.C. – época imperial (ss. I–II d.C. en minas ibéricas) | Vitruvio X.6; restos de madera en Sotiel Coronada (Huelva) | Bombeo de lodos, depuradoras, microhidráulica | Media–alta (sellado helicoidal estanco) | Alta (principio y uso minero) | [archimedes-screw.md](archimedes-screw.md) |
| **Clepsidra de Karnak** | Egipto | Dinastía XVIII, Amenhotep III (c. 1390–1352 a.C.) | Vaso de calcita JE 37525 (El Cairo / NMEC) | Compensación geométrica de presión hidrostática | Alta (talla en piedra/cerámica y calibrado del orificio) | Alta (objeto físico completo con escalas) | [karnak-clepsydra.md](karnak-clepsydra.md) |
| **Shaduf (cigoñal)** | Egipto | Dinastía XIX, Ramsés II (c. 1290–1224 a.C.) | Pintura de la tumba de Ipuy (TT217); facsímil Met 30.4.115 | Riego manual de bajo esfuerzo con contrapeso | Baja (postes, pértiga, contrapeso y recipiente) | Alta (técnica viva e iconografía segura) | [egyptian-shaduf.md](egyptian-shaduf.md) |
| **Metate y mano** | Maya | Clásico tardío (Joya de Cerén, c. 600–671 d.C.) | Contextos domésticos *in situ* y etnoarqueología | Molienda manual sin electricidad y nixtamalización | Media (talla en roca volcánica tenaz) | Alta (técnica viva y contexto primario) | [maya-metate.md](maya-metate.md) |
| **Quipu (khipu)** | Incas | Horizonte Tardío (c. 1400–1532 d.C.) y época colonial temprana | ~600–1.400 ejemplares en museos y archivos digitales | Codificación táctil de datos numéricos y categóricos | Baja (cordelería y nudos); alta (decodificación semántica) | Alta en estructura decimal; baja–media en lectura no numérica | [inca-quipu.md](inca-quipu.md) |
| **Olla de riego enterrada** | China | Dinastía Han occidental (s. I a.C.) | *Fan Shengzhi shu*, citado en el *Qimin yaoshu* (c. 533–544 d.C.) | Microriego subterráneo de alta eficiencia hídrica | Baja (alfarería porosa sin esmaltar) | Media–alta (fuente textual indirecta + eficacia experimental moderna) | [olla-irrigation.md](olla-irrigation.md) |

## Nota metodológica

Todos los informes siguen una estructura uniforme de **11 secciones académicas**, más una **cronología breve**, un **glosario técnico** y una nota de **recreación 3D**. Para evitar confundir evidencia con conjetura, cada afirmación relevante se clasifica con dos etiquetas explícitas:

- **Tipo de afirmación:**
  - **[Hecho documentado]**: dato respaldado directamente por un objeto preservado, un contexto excavado publicado, una fuente primaria identificada o un registro institucional verificado.
  - **[Hipótesis]**: explicación propuesta y falsable que carece aún de confirmación definitiva o compite con alternativas.
  - **[Interpretación]**: lectura histórica, funcional o simbólica construida a partir de varios indicios y marcos comparativos.
- **Grado de certeza:**
  - **Alta**: amplio consenso académico y respaldo directo verificable.
  - **Media**: buena plausibilidad con márgenes cronológicos, técnicos o de procedencia abiertos.
  - **Baja**: evidencia indirecta, fragmentaria o no verificada de forma independiente.

> **Advertencia sobre réplicas y legalidad.** Los modelos 3D del repositorio son **reconstrucciones paramétricas educativas e interpretativas**. No son escaneos de piezas de museo ni sustituyen la documentación oficial de conservación. Tampoco se incluyen afirmaciones definitivas sobre autenticidad o legalidad cuando falta documentación de cadena de custodia.
