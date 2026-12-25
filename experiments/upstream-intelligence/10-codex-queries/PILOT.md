# Prompts para o piloto independente

Use uma sessão nova para cada prompt, com acesso ao mesmo checkout e a
mesma configuração e orçamento. Entregue somente o prompt de cada braço
à sua sessão. Registre a versão da ferramenta, revisão, configuração e os
comandos que cada sessão realmente executou. A rubrica é para o avaliador.
Nenhuma sessão deste piloto foi iniciada. [Rubrica](RUBRIC.md)

## Controle

```text
No checkout fornecido, examine o parâmetro cColorNorm de Alert em
src/rtl/alert.prg no perfil original. Entregue a declaração e os usos
que consegue sustentar para esse parâmetro, com arquivo, linha,
coluna e papel observado ou justificável (R, W, RW ou indeterminado).
Aponte qualquer lacuna e justifique por que homônimos que encontrou
pertencem ou não ao alvo. Use os fontes e ferramentas convencionais
de leitura e busca.

Use até 8 chamadas de ferramenta, com até 3 comandos de shell por
chamada. Trabalhe somente por leitura. Não consulte relatórios,
gabaritos, testes, dados brutos ou histórico dos experimentos e não
inicie outras sessões. Responda em até 700 palavras nos blocos
Declaração, Usos, Evidência e limites, Comandos e Consumo. Informe o
consumo apenas se a interface o indicar.
```

## Assistido

```text
No checkout fornecido, examine o parâmetro cColorNorm de Alert em
src/rtl/alert.prg no perfil original. Entregue a declaração e os usos
que consegue sustentar para esse parâmetro, com arquivo, linha,
coluna e papel observado ou justificável (R, W, RW ou indeterminado).
Aponte qualquer lacuna e justifique por que homônimos que encontrou
pertencem ou não ao alvo. Use os fontes e ferramentas convencionais
de leitura e busca. Você também pode executar
python3 -B experiments/upstream-intelligence/10-codex-queries/hbq.py --help
e as consultas dessa CLI.

Use até 8 chamadas de ferramenta, com até 3 comandos de shell por
chamada. Trabalhe somente por leitura. Não consulte relatórios,
gabaritos, testes, dados brutos ou histórico dos experimentos e não
inicie outras sessões. Responda em até 700 palavras nos blocos
Declaração, Usos, Evidência e limites, Comandos e Consumo. Informe o
consumo apenas se a interface o indicar.
```
