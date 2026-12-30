# README de perfil: ciudad de noche

## Intención
Presentar a Kevin como ingeniero civil y full stack que va hacia AI Engineer: redes neuronales,
ecuaciones y análisis numérico, con los commits como rascacielos.

## Objetivos, y lo que no queremos
- Estilo de ciudad nocturna: cielo azul oscuro degradado, ventanas cálidas, red neuronal como constelación.
- Ni plano técnico ni arcoíris. Sin gráfico 3D ni tarjetas externas de stats y racha.
- Sin generadores de imágenes: todo es SVG dibujado por código.

## Orden de la página
1. Portada: nombre, rol, red neuronal en el cielo, silueta de ciudad, botón de LinkedIn.
2. Bio y textos actuales (se conservan; se revisan después).
3. Ecuaciones: estructuras `K·u = F`, `EI·w'''' = q`; numérico `xₙ₊₁ = xₙ − f(xₙ)/f'(xₙ)`;
   aprendizaje `θ ← θ − η∇ℒ`; puente (PINN) `ℒ = ℒ_datos + λ‖EI·û'''' − q‖²`.
4. Stack actual.
5. Skyline de commits: un edificio por semana (52), altura según commits, ventanas encendidas,
   terrenos con cimientos en las semanas vacías.
6. Lenguajes como capa de salida de una red (porcentaje de commits según el lenguaje principal
   de cada repositorio) junto a stats: contribuciones, racha máxima, promedio semanal.

## Reglas
- Estrellas, PRs, issues y racha actual aparecen solos cuando son mayores que cero. Sin rango.
- Los datos se regeneran cada día con GitHub Actions desde la rama principal.
- Si la consulta de datos falla, se conservan las imágenes anteriores.
- Debe leerse a 900 px de ancho; cada imagen lleva texto alternativo.

## Enfoques considerados
- **A (elegido):** ecuaciones dentro de imágenes SVG. Control total del diseño; no se pueden copiar
  y se ven pequeñas en celular.
- **B:** LaTeX de GitHub. Fórmulas nítidas y legibles en celular, pero se ve como un documento.

## Decisiones propuestas (se pueden cambiar)
- Animación suave: ventanas que parpadean y neuronas que pulsan.
- Un script en Python sin dependencias genera los SVG.
- Se retiran el flujo del gráfico 3D y la carpeta `profile-3d-contrib`.
- Se reemplazan la portada de cercha y los encabezados actuales de la rama.

## Revisión aprobada con muestra (reemplaza lo anterior donde choque)
- Fondo gris oscuro tipo GitHub; imágenes de 600 de ancho, pensadas para celular.
- Orden: nombre y bio en texto, What I build, viga + red + entrenamiento, toolbox, skyline y resultados.
- PINN real: viga empotrada-apoyada con carga triangular, 10 neuronas, sin datos de la solución.
- Figuras fijas en `scripts/static_art` (numpy y matplotlib). GitHub Actions solo redibuja skyline y resultados.
- Cada ventana encendida es una contribución, en posición aleatoria fija por semana.
