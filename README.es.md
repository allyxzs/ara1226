<p align="center"><img src="assets/demo.gif" alt="Demo de ARA 1226" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo de ARA 1226" width="120"></p>

# ARA 1226 — Consultor de Producción Industrial

**Encuentra el cuello de botella de la fábrica antes de que él encuentre tu plazo — solo en tu máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1226/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1226 diagnostica cuellos de botella en una línea de producción industrial y sugiere mejoras priorizadas. Para cada estación (tiempo de ciclo, máquinas/operadores en paralelo, disponibilidad, desecho) calcula la capacidad efectiva en unidades buenas/hora, la utilización frente a la demanda, el margen y la carga al ritmo del cuello de botella; luego nombra el cuello de botella, comprueba demanda y takt, estima unidades por turno, simula una máquina/operador más en el cuello de botella y ordena sugerencias (déficit en el cuello de botella, desecho alto, disponibilidad baja, capacidad ociosa).

- Panel embudo de vidrio azul hielo: el ancho de los segmentos es la capacidad de las estaciones y el segmento rosa estrecho es el cuello de botella; haz clic en un segmento y arrastra el escenario de demanda
- Gráfico de capacidad generado por el propio código, con la línea de demanda
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada; sugerencias localizadas en los tres idiomas
- CLI + API JSON local, demo determinista sin conexión, cero dependencias

## Interfaz

![ARA 1226](assets/print.png)

## Gráfico generado por el propio código

![gráfico](assets/grafico.svg)

## Cómo ejecutar

Sin dependencias externas. Solo la biblioteca estándar de Python 3.

```bash
./bin/ara1226 demo
./bin/ara1226 demo --lang es
./bin/ara1226 diagnostico exemplo/linha.json
./bin/ara1226 grafico assets/grafico.svg
./bin/ara1226 serve   # http://127.0.0.1:12260
make check
```

## Demo determinista

```text
ARA 1226 — Consultor de Producción Industrial (demo, 2026-12-17)
- Cutting      cycle    45s x2  avail 92%  scrap 1%  capacity  145.7/h  util 41.2%
- Welding      cycle    90s x3  avail 88%  scrap 2.5%  capacity  103.0/h  util 58.3%
- Painting     cycle   120s x2  avail 85%  scrap 3%  capacity   49.5/h  util 121.3% <-- CUELLO DE BOTELLA
- Assembly     cycle    60s x4  avail 95%  scrap 0.8%  capacity  226.2/h  util 26.5%
- Inspection   cycle    30s x2  avail 97%  scrap 0.2%  capacity  232.3/h  util 25.8%
línea 49.5/h · cuello de botella: Painting · demanda 60/h · takt 60.0s · 396/480 per shift
sugerencias:
  [1] El cuello de botella Painting hace 49.5/h, faltan 10.5/h para la demanda (60/h). Una máquina/operador más allí eleva la línea a 74.2/h.
```

## Ejemplo de entrada

Mira [`exemplo/linha.json`](exemplo/linha.json) — datos ficticios y fijos (fecha de referencia 2026-12-17), totalmente sin conexión. Cada estación recibe `name`, `cycle_s`, `machines`, `availability_pct` y `scrap_pct`; la línea recibe `demand_per_hour` y `shift_hours`.

## API local

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1226","porta":12260}` |
| GET | `/api/demo` | diagnóstico de la demo determinista |
| POST | `/api/diagnostico` | diagnostica `{"stations":[...],"demand_per_hour":60,"shift_hours":8}` |

## Pruebas

```bash
make test
make check   # pruebas + diff del gráfico byte a byte + demo + ejemplo
```

## Privacidad

Funciona solo en `127.0.0.1:12260`, sin conexión, sin telemetría, sin CDN y sin nube. Tus datos de producción nunca salen de tu máquina. La interfaz es trilingüe (EN predeterminado, PT, ES) con la preferencia guardada en `localStorage`.

## Límites honestos

Es un diagnóstico aritmético local a partir de los números que aportas: asume tiempos de ciclo estables y estaciones independientes, y no modela colas, variabilidad, setups más allá de la disponibilidad ni restricciones de material. **No** sustituye la ingeniería industrial ni la consultoría profesional, los estudios de tiempos y métodos, ni el análisis de seguridad. Valida cualquier cambio en la línea real con profesionales cualificados.

## Licencia

MIT © 2026 allyxzs. Mira [LICENSE](LICENSE).
