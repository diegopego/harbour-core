# Upstream 04 — Literais de regra no PP do Harbour

A variante experimental liga o identificador fixo do resultado de uma
regra ao token entregue por `hb_pp_tokenGet`. A consulta inversa opera
sobre as ocorrências avaliadas do PP. [Relatório](REPORT.md) · [Especificação](SPEC.md)

## Reprodução

Execute da raiz do checkout em Linux com GCC, Python 3.10 ou posterior,
Git, GNU patch e o build local compatível em `bin/linux/gcc` e
`lib/linux/gcc`. São necessários `harbour`, `hbmk2`, as bibliotecas
locais e o cabeçalho gerado `include/hbverbld.h`. O comando escreve
JSON em stdout, usa uma área vazia em `/tmp` e a remove ao sair.
Divergências de paridade, origem ou mutação encerram com status
diferente de zero. `--reference` executa só a prova inicial de 03.
[Proveniência](BASE.md)

```sh
experiments/upstream-intelligence/04-pp-literals/reproduce.sh
```

## Consultas sobre os dados publicados

Localize a origem da sequência 24 de survivor. A ocorrência é
identificada pela configuração e sequência do processo. A chave física
contém caminho relativo, SHA-256 do conteúdo e intervalo
`[início,fim)` em bytes.

```sh
cd experiments/upstream-intelligence/04-pp-literals
python3 -B query.py results/observations.json direct survivor 24
```

Liste os usos do literal `LeftHit` no CH compartilhado, com a revisão
observada. As contagens zero correspondem a configurações que leram o
CH nessa revisão. As sequências se referem às ocorrências avaliadas.

```sh
python3 -B query.py results/observations.json inverse profile.ch \
  331a713e0f7ff56d5d7cf3ad386f6de5a34aa9eeab1271ec2ba5b44e3baa3df7 73 80
```

Os [dados completos](results/observations.json) incluem os registros de
origem, as arestas de identidade, a cobertura, os controles de paridade
e os efeitos das mutações. O [manifesto da repetição](results/repeat.json)
registra o hash do JSON e das trilhas de cada uma das duas execuções.
