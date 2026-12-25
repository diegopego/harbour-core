# Upstream 05 — Consultas de proveniência do PP

Na raiz do checkout com o build compatível, reproduza e compare as
duas execuções e os resultados publicados com um comando.

```sh
bash experiments/upstream-intelligence/05-pp-coverage/reproduce.sh --check
```

Dependências locais incluem Bash, Git, GCC, patch, Python 3.10+ e os
artefatos GCC de Harbour em `bin/linux/gcc` e `lib/linux/gcc`.
Sem `--check`, o script escreve a reprodução completa em JSON no
stdout, inclusive o índice do PRG real. A conferência byte a byte do
material publicado usa os mesmos binários e metadados de ambiente.
Os arquivos versionados em `results/` trazem o índice das fixtures,
a prova inicial, observações inclusive uma amostra da unidade real,
e o manifesto das duas execuções.

```sh
cd experiments/upstream-intelligence/05-pp-coverage
python3 -B coverage_query.py results/index.json direct survivor 17
python3 -B coverage_query.py results/index.json inverse \
  survivor.prg 4520bfabc7e8025e2955bb3fa3cda03ea6f3a74c955464a0bfd547fa756f6f16 \
  66 70 --case survivor
```

Sem `--case`, a inversa responde para todas as configurações do
arquivo. O caminho completo é relativo ao diretório das entradas
da fixture ou à raiz do Core, conforme a configuração. A chave usa
SHA-256 minúsculo e o intervalo inteiro `[início,fim)` em bytes.
Um intervalo que corta ou inclui parcialmente outra chave conhecida
é insuficiente. A sequência direta é a posição no fluxo público total,
incluindo os tipos que ficam fora do índice. O arquivo de índices é
conferido contra a projeção independente do fluxo nativo antes de
responder. Uma divergência produz JSON de erro e status 2.

| Estado | Significado |
| --- | --- |
| `vinculos` | As sequências listadas têm a origem pedida, com multiplicidade. |
| `zero_observado` | O intervalo tem evidência nativa de entrada ou pertence à lista explícita de intervalos de teste. Nenhum dos vínculos atribuídos no universo da configuração corresponde à chave. |
| `insuficiente` | A resposta fornece o motivo, como configuração ausente, revisão diferente, intervalo sem evidência, sequência de outro tipo, origem perdida, entrada em memória ou falha do PP. |

A resposta inclui `may_miss_links` quando há ocorrências sem origem
ou a consulta está fora da cobertura. Um zero com esse campo verdadeiro
continua inconclusivo. A evidência de entrada diz que o lexer viu um
intervalo, inclusive em diretivas descartadas. A lista explícita só
contém os dois intervalos de `profile.ch` exercitados por mutações.
Contagens de vínculos dizem respeito àquela revisão, unidade, perfil e
tipo nativo. Uma edição pode mudar composição, escolha de regra ou
outros tokens mesmo quando a consulta retorna zero.
[Resultados e limites](REPORT.md)
