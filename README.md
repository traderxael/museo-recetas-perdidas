# Recetas perdidas · museo 3D

Museo web educativo con dos salas:

1. **Sala I · Recetas perdidas:** cuatro materiales antiguos que la ciencia vuelve a investigar (**hormigón romano**, **azul egipcio**, **caucho maya** y **chuño inca**).
2. **Sala II · Herramientas que podemos recrear:** siete artefactos y dispositivos históricos con modelos 3D paramétricos ligeros (**Build123d**) e informes académicos de 11 secciones con grado de certeza y fuentes verificables.

[Ver en GitHub Pages](https://traderxael.github.io/museo-recetas-perdidas/) · [Repositorio](https://github.com/traderxael/museo-recetas-perdidas) · [Índice de informes](docs/informes/README.md)

> **Alcance y seguridad.** Este proyecto es educativo y de divulgación científica. No contiene fórmulas operativas de armas, incendiarios ni sustancias tóxicas. Las “recetas” se describen a nivel de ingredientes y principios, no como procedimientos listos para reproducir.

## Ver y validar el museo

La página usa modelos `.glb` locales y el visor web `<model-viewer>`. Por seguridad del navegador, los archivos 3D deben servirse por HTTP; abrir `index.html` con `file://` puede bloquear la carga.

```bash
# Validar JSON, activos, cabeceras GLB, límites de tamaño e informes
npm run validate

# Servir localmente
python3 -m http.server 8000
# abrir http://localhost:8000
```

También existe `npm test` (requiere Chrome/Chromium local) para comprobar renderizado, filtros y ausencia de desbordamiento horizontal.

## Sala I · Recetas perdidas

| Cultura | Material | Estado | Por qué importa hoy |
| --- | --- | --- | --- |
| Roma | Hormigón marino | Documentado; proceso fino perdido | Cementos duraderos y autorreparables |
| Egipto | Azul egipcio | Receta perdida; reconstruida | Pigmentos infrarrojos y tintas de seguridad |
| Maya | Caucho | Parcialmente reconstruido | Polímeros vegetales sostenibles |
| Incas | Chuño | Técnica viva | Liofilización y seguridad alimentaria |

## Sala II · Herramientas que podemos recrear

| Cultura | Pieza | Evidencia principal | Utilidad hoy | Informe |
| --- | --- | --- | --- | --- |
| Roma | Groma romana | Piezas metálicas de la *Officina di Vero*, Pompeya (MANN Nápoles) | Didáctica de replanteo ortogonal | [roman-groma.md](docs/informes/roman-groma.md) |
| Roma | Tornillo de Arquímedes | Vitruvio X.6; restos de madera en Sotiel Coronada (Huelva) | Bombeo de lodos y microhidráulica | [archimedes-screw.md](docs/informes/archimedes-screw.md) |
| Egipto | Clepsidra de Karnak | Calcita, Amenhotep III (JE 37525, El Cairo / NMEC) | Compensación hidrostática pasiva | [karnak-clepsydra.md](docs/informes/karnak-clepsydra.md) |
| Egipto | Shaduf (cigoñal) | Tumba de Ipuy TT217 (facsímil Met 30.4.115) | Riego manual con contrapeso | [egyptian-shaduf.md](docs/informes/egyptian-shaduf.md) |
| Maya | Metate y mano | Contextos domésticos *in situ* en Joya de Cerén | Molienda manual sin electricidad | [maya-metate.md](docs/informes/maya-metate.md) |
| Incas | Quipu (khipu) | ~600–1.400 ejemplares/fragmentos en museos y archivos digitales | Codificación táctil decimal | [inca-quipu.md](docs/informes/inca-quipu.md) |
| China | Olla de riego enterrada | *Fan Shengzhi shu* (s. I a.C.), citado en el *Qimin yaoshu* | Microrriego subterráneo eficiente | [olla-irrigation.md](docs/informes/olla-irrigation.md) |

## Estructura

```text
museo-recetas-perdidas/
├── index.html
├── assets/
│   ├── css/styles.css
│   ├── js/app.js
│   └── img/
│       ├── *.webp
│       └── tools/*.svg
├── data/
│   ├── recipes.json
│   └── tools.json
├── docs/
│   └── informes/*.md
├── models/
│   ├── *.glb
│   └── tools/*.glb
├── tools/
│   ├── cad/*.py
│   ├── smoke.mjs
│   └── validate-data.mjs
└── README.md
```

## Modelos 3D

- **Sala I (materiales):** cuatro modelos generados con **Hyper3D Rodin** (GLB). Son reconstrucciones interpretativas, no piezas arqueológicas escaneadas.
- **Sala II (herramientas):** siete reconstrucciones **paramétricas propias** construidas con **Build123d** (`tools/cad/*.py`), exportadas como GLB ligeros con materiales PBR y pósters SVG de proyección isométrica. Todas las medidas no verificadas directamente en catálogo se señalan como interpretativas en su informe.

## Fuentes

Las referencias completas están en cada ficha, en `data/recipes.json`, en `data/tools.json` y en los informes de `docs/informes/`. No se incluyen URLs ni números de inventario inventados.

## Licencia

- Código, scripts CAD y diseño: MIT.
- Datos, informes y modelos Build123d propios (`models/tools/*.glb`, `assets/img/tools/*.svg`): CC BY 4.0.
- Modelos de materiales Hyper3D (`models/*.glb`): uso educativo; revisa los términos de Hyper3D antes de redistribuirlos comercialmente.
