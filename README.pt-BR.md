<p align="center"><img src="assets/demo.gif" alt="Demo do ARA 1226" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 1226" width="120"></p>

# ARA 1226 — Consultor de Produção Industrial

**Encontre o gargalo da fábrica antes que ele encontre seu prazo — só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1226/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1226 diagnostica gargalos numa linha de produção industrial e sugere melhorias priorizadas. Para cada estação (tempo de ciclo, máquinas/operadores em paralelo, disponibilidade, refugo) ele calcula a capacidade efetiva em unidades boas/hora, a utilização frente à demanda, a folga e a carga no ritmo do gargalo; depois nomeia o gargalo, confere demanda e takt, estima unidades por turno, simula uma máquina/operador a mais no gargalo e ordena sugestões (falta no gargalo, refugo alto, disponibilidade baixa, capacidade ociosa).

- Painel funil de vidro azul gelo: a largura dos segmentos é a capacidade das estações e o segmento rosa estreito é o gargalo; clique num segmento e arraste o cenário de demanda
- Gráfico de capacidade gerado pelo próprio código, com a linha de demanda
- Interface trilíngue EN (padrão) / PT / ES com preferência salva; sugestões localizadas nos três idiomas
- CLI + API JSON local, demo determinística offline, zero dependências

## Interface

![ARA 1226](assets/print.png)

## Gráfico gerado pelo próprio código

![gráfico](assets/grafico.svg)

## Como rodar

Sem dependências externas. Só a biblioteca padrão do Python 3.

```bash
./bin/ara1226 demo
./bin/ara1226 demo --lang pt
./bin/ara1226 diagnostico exemplo/linha.json
./bin/ara1226 grafico assets/grafico.svg
./bin/ara1226 serve   # http://127.0.0.1:12260
make check
```

## Demo determinística

```text
ARA 1226 — Consultor de Produção Industrial (demo, 2026-12-17)
- Cutting      cycle    45s x2  avail 92%  scrap 1%  capacity  145.7/h  util 41.2%
- Welding      cycle    90s x3  avail 88%  scrap 2.5%  capacity  103.0/h  util 58.3%
- Painting     cycle   120s x2  avail 85%  scrap 3%  capacity   49.5/h  util 121.3% <-- GARGALO
- Assembly     cycle    60s x4  avail 95%  scrap 0.8%  capacity  226.2/h  util 26.5%
- Inspection   cycle    30s x2  avail 97%  scrap 0.2%  capacity  232.3/h  util 25.8%
linha 49.5/h · gargalo: Painting · demanda 60/h · takt 60.0s · 396/480 per shift
sugestões:
  [1] O gargalo Painting faz 49.5/h, faltam 10.5/h para a demanda (60/h). Uma máquina/operador a mais ali eleva a linha a 74.2/h.
```

## Exemplo de entrada

Veja [`exemplo/linha.json`](exemplo/linha.json) — dados fictícios e fixos (data de referência 2026-12-17), totalmente offline. Cada estação recebe `name`, `cycle_s`, `machines`, `availability_pct` e `scrap_pct`; a linha recebe `demand_per_hour` e `shift_hours`.

## API local

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1226","porta":12260}` |
| GET | `/api/demo` | diagnóstico da demo determinística |
| POST | `/api/diagnostico` | diagnostica `{"stations":[...],"demand_per_hour":60,"shift_hours":8}` |

## Testes

```bash
make test
make check   # testes + diff do gráfico byte a byte + demo + exemplo
```

## Privacidade

Roda só em `127.0.0.1:12260`, offline, sem telemetria, sem CDN e sem nuvem. Seus dados de produção nunca saem da sua máquina. A interface é trilíngue (EN padrão, PT, ES) com a preferência salva em `localStorage`.

## Limites honestos

É um diagnóstico aritmético local a partir dos números que você fornece: assume tempos de ciclo estáveis e estações independentes, e não modela filas, variabilidade, setups além da disponibilidade nem restrições de material. **Não** substitui engenharia industrial ou consultoria profissional, estudos de tempos e métodos, nem análise de segurança. Valide qualquer mudança na linha real com profissionais qualificados.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
