# Recetas perdidas · museo 3D

Cuatro materiales antiguos que la ciencia vuelve a investigar: **hormigón romano**, **azul egipcio**, **caucho maya** y **chuño inca**. Cada ficha incluye una reconstrucción 3D, el estado de la evidencia, por qué importa hoy y cómo se estudia.

[Ver en GitHub Pages](https://traderxael.github.io/museo-recetas-perdidas/) · [Repositorio](https://github.com/traderxael/museo-recetas-perdidas)

> **Alcance y seguridad.** Este proyecto es educativo y de divulgación científica. No contiene fórmulas operativas de armas, incendiarios ni sustancias tóxicas. Las “recetas” se describen a nivel de ingredientes y principios, no como procedimientos listos para reproducir.

## Ver el museo

La página usa modelos `.glb` locales y el visor web `<model-viewer>`. Por seguridad del navegador, los archivos 3D deben servirse por HTTP; abrir `index.html` con `file://` puede bloquear la carga.

```powershell
# desde esta carpeta
python -m http.server 8000
# abrir http://localhost:8000
```

También puedes publicar la carpeta en GitHub Pages o cualquier hosting estático.

## Contenido

| Cultura | Material | Estado | Por qué importa hoy |
| --- | --- | --- | --- |
| Roma | Hormigón marino | Documentado; proceso fino perdido | Cementos duraderos y autorreparables |
| Egipto | Azul egipcio | Receta perdida; reconstruida | Pigmentos infrarrojos y tintas de seguridad |
| Maya | Caucho | Parcialmente reconstruido | Polímeros vegetales sostenibles |
| Incas | Chuño | Técnica viva | Liofilización y seguridad alimentaria |

## Estructura

```text
museo-recetas-perdidas/
├── index.html
├── assets/
│   ├── css/styles.css
│   ├── js/app.js
│   └── img/*.webp
├── data/recipes.json
├── models/*.glb
└── README.md
```

## Modelos 3D

Los cuatro modelos se generaron con **Hyper3D Rodin** (GLB, calidad media) y se incluyen aquí para visualización educativa. Son reconstrucciones interpretativas, no piezas arqueológicas escaneadas.

## Fuentes

Las referencias completas están en cada ficha y en `data/recipes.json`. Las fuentes antiguas (Vitruvio, Plinio) se citan por libro; las modernas se citan por autor y año. No se incluyen URLs inventadas.

## Licencia

- Código y diseño: MIT.
- Datos y textos: CC BY 4.0.
- Modelos 3D: uso educativo; revisa los términos de Hyper3D antes de redistribuirlos comercialmente.