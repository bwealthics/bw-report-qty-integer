# Changelog — Cantidades enteras sin decimales en documentos

Todas las modificaciones relevantes de este módulo. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado es
el de Odoo: `18.0.MAJOR.MINOR.PATCH`, donde `18.0` es la serie de Odoo.

## [18.0.1.0.0] - 2026-12-15

### Añadido

- Extensión de `ir.qweb.field.float`: una cantidad con la precisión decimal
  `Product Unit of Measure` que, redondeada a esa precisión, sea entera se
  imprime sin decimales (5 en vez de 5.00). Cubre los `t-field` de campos con
  `digits="Product Unit of Measure"` y los `t-out`/`t-esc` con
  `decimal_precision: 'Product Unit of Measure'`. Las fracciones no cambian.
