# Backlog de diagnósticos e consultas determinísticas

Decisões propostas para investigação. A prioridade atual é preservar no
compilador a semântica e a origem dos nós descritos na seção 71 do
[diário](identity.md). As duas frentes abaixo usam o mesmo contrato de
fatos. Nenhuma depende de expor a gramática aos consumidores.

## D1 — Separar diagnóstico da linguagem e política do projeto

**Quando começar.** Assim que o fluxo nativo distinguir operação,
grafia física e expansão de PP nos casos abaixo. O primeiro piloto pode
usar os eventos atuais de operadores. Adiar correções automáticas até
conhecer todos os consumidores do trecho editado.

**Piloto realizado.** Ver [medição das quatro variantes](lint-cost.md).
A regra de atribuição foi testada com operadores físicos em PRG e CH.
A política de comparação de strings continua no backlog.

**Hipótese.** O compilador determina o significado, a resolução de nomes,
as ambiguidades e os erros da linguagem. O projeto decide se quer
restringir uma construção válida. Comparar uma regra no compilador com a
mesma política num observador Harbour. Oferecer ao usuário uma execução
única pelo build, com códigos estáveis, localização, severidade e saída
estruturada comuns. Preservar os avisos existentes ao desligar as regras
novas. Medir tempo, memória, diagnósticos duplicados e falsos positivos.

| Regra candidata | Fato necessário | Caso de controle |
|---|---|---|
| Preferir `:=` para atribuição | Operação ASSIGN e grafia física `=` | Uma comparação EQUAL no mesmo comando permanece intacta |
| Revisar igualdade de strings | Operação EQUAL, tipo e dependência de SET EXACT | `==` pode mudar o resultado. Não oferecer troca mecânica |
| Exigir origem explícita de variável | Vínculo escolhido, resolução ambígua ou assumida | Distinguir campo, local, MEMVAR declarada e acesso `m->` |
| Restringir escopo dinâmico | Declaração PRIVATE, PUBLIC ou PARAMETERS e seus usos | Separar criação, declaração MEMVAR e acesso. Incluir chamadas entre PRGs |

Avaliar por regra os níveis desligado, aviso e erro. Para exceções
locais, testar um módulo autorizado e outro consumidor do mesmo CH.
Decidir em separado onde exibir o aviso, onde aplicar a política e onde
uma correção é válida. Mostrar a definição da regra e a chamada externa
quando disponíveis. Uma expansão pode consumir argumentos escritos no PRG.
Origem ausente ou compartilhada exige explicação do impacto.

### Evidência inicial no fork

Em Linux/GCC, com -n e saída HRB, PRIVATE cPrivate seguido de atribuição
e leitura pelo nome simples gerou W0001 em -w1. O acesso m->cPrivate não
produziu esse aviso. Com -v as referências simples produziram W0002 e o
compilador assumiu MEMVAR. Com -a os dois avisos sumiram nesse exemplo.
Um nome desconhecido continuou gerando W0001 com -a. Declarar MEMVAR
cDeclared e PRIVATE cDeclared e acessar o nome simples compilou com
-w3 -es2. Logo, um projeto que queira proibir PRIVATE precisa de uma regra
distinta. -es2 afetou o resultado global da compilação com avisos.

Ver [geração de variáveis](../../src/compiler/hbmain.c),
[avisos](../../src/compiler/hbgenerr.c) e
[comparação de strings](../../src/vm/itemapi.c).

| Expressão | SET EXACT | Resultado observado |
|---|---|---|
| `"ABC" = "AB"` | OFF | .T. |
| `"AB" = "ABC"` | OFF | .F. |
| `"ABC" == "AB"` | OFF | .F. |
| `"AB " = "AB"` | ON | .T. |
| `"AB " == "AB"` | ON | .F. |

O último par usa um espaço final. O ensaio executado usou variáveis
para evitar dobramento de constantes. Acrescentar operadores sobrecarregados
e referências sob diferentes perfis de compilação à matriz de regressão.

### D1.1 — Desigualdade parcial e exata de strings

Investigar uma regra independente para comparações dependentes de SET EXACT.
O ensaio [strings.prg](../../tests/ast/lint/strings.prg) executa 12 pares
com seis operadores ou expressões por par. Na VM, hb_vmEqual e hb_vmNotEqual
usam hb_itemStrCmp com HB_FALSE e testam o resultado contra zero em sentidos
opostos. Para strings, hb_vmExactlyEqual exige tamanho igual e bytes iguais.
Ver [hvm.c](../../src/vm/hvm.c) e [itemapi.c](../../src/vm/itemapi.c).

| SET EXACT | a | b | `a = b` | `a != b` | `!(a == b)` |
|---|---|---|---|---|---|
| OFF | `"ABC"` | `"AB"` | .T. | .F. | .T. |
| OFF | `"AB"` | `"ABC"` | .F. | .T. | .T. |
| OFF | `"AB"` | `""` | .T. | .F. | .T. |
| ON | `"ABC"` | `"AB"` | .F. | .T. | .T. |
| ON | `"AB "` | `"AB"` | .T. | .F. | .T. |

Nos pares testados, `<>` e `#` tiveram o mesmo resultado que `!=`.
Com EXACT desligado, a string da direita pode ser prefixo da esquerda.
Com EXACT ligado, os espaços finais continuam relevantes para a escolha
entre igualdade comum e exata. O PP normaliza `!=` para `<>`. Usar a
origem física se for preciso citar o operador que o autor escreveu.

**Decisão pendente.** Avaliar uma política opcional que peça intenção
explícita para prefixo e desigualdade exata. Começar por tipos comprovados
pelo compilador. Não converter automaticamente `a != b` em `!(a == b)`.
Testar alterações de SET EXACT em chamadas, collation, literais otimizados,
operadores sobrecarregados e macros antes de ampliar o escopo. Uma troca
textual pode inverter a condição de negócio.

**Critério de saída.** Repetir com a loja e uma biblioteca real. A regra
de atribuição deve localizar o operador certo no exemplo SAVE de
[hooks](../../tests/ast/hooks/business.ch). A migração de aviso para
erro deve preservar os diagnósticos das demais regras e impedir a
publicação do alvo reprovado. Testar diferenças entre build e editor.

## A1 — Consultas e refatoração para agentes e editores

**Quando começar.** Definir casos de aceitação desde já com o hbref.
Abrir a implementação do protocolo após haver identidade e cobertura
exportadas pelo compilador para o primeiro conjunto de símbolos.
Começar por rotinas e referências entre PRGs e CHs. Manter índices
derivados descartáveis e verificáveis contra os fatos do compilador.

**Pergunta.** Dado o mesmo estado, como obter a menor resposta suficiente
para tomar a próxima decisão, inclusive quando a cobertura é parcial?

1. Abrir um snapshot imutável com fontes, conteúdo ainda não salvo quando
   solicitado, perfis e opções efetivas, dependências, versão do compilador
   e esquema. Usar caminhos relativos ao projeto e intervalos de bytes
   com fim exclusivo. Identificadores de símbolo valem no snapshot.
2. Resolver por posição ou declaração qualificada. Devolver candidatos
   ordenados quando houver homônimos. Permitir consultar definição,
   referências, chamadas, origem no PP, diagnósticos e impacto em lote,
   no mesmo snapshot. A ordem de conclusão não muda a ordem da resposta.
3. Retornar contagens, cobertura, lacunas e exemplos curtos por padrão.
   Recuperar detalhes, trechos e evidências por identificador. Paginar
   com cursor preso à consulta e ao snapshot. Diferenciar ausência
   comprovada, cobertura parcial e índice desatualizado.
4. Preparar um plano conjunto para várias mudanças. Detectar conflitos,
   captura de nomes, sobreposição de edições e efeitos de uma regra CH
   compartilhada antes da escrita. Informar arquivos, operações, riscos,
   perfis validados, edições e testes afetados. Permitir buscar o diff
   separadamente. Não publicar um resumo que esconda lacunas ou riscos.
5. Validar o plano em cópia isolada e conferir vínculos antes e depois.
   Aplicar pelo planId após autorização, com verificação de versão e
   hashes. Serializar escritas conflitantes. Repetir um pedido após
   interrupção deve consultar o estado da operação, sem aplicar duas vezes.
   Preservar a recuperação existente e emitir recibo com o novo snapshot.

Exemplo de contrato proposto, ainda sem comando correspondente. A busca
e a explicação podem compartilhar o mesmo alvo. O identificador da
requisição serve para correlacionar respostas, sem depender da ordem
de conclusão.

```json
{
  "version": 1,
  "snapshot": "s1",
  "target": { "module": "src/fabrica.prg", "routine": "Emitir" },
  "queries": [
    { "id": "refs", "op": "references", "limit": 20 },
    { "id": "impact", "op": "impact", "include": ["profiles", "tests", "pp"] }
  ]
}
```

Começar com uma CLI que aceite JSON por stdin e devolva JSON por stdout.
Reservar stderr para mensagens humanas. Usar JSON Lines para grandes
fluxos. Testar um processo persistente se o custo de inicialização
justificar. Manter fora do resultado canônico tempos, IDs de processo e
outros dados voláteis. Um editor pode usar a mesma API para exibir listas
e diferenças. Nenhuma consulta de identidade exige embeddings.

### Linha de base experimental

No mesmo checkout, com o mesmo índice, probe e perfil da loja, executar
em processos distintos com PYTHONHASHSEED 1, 2 e 3, conforme a seção 69
do diário. A busca por Emitir devolveu uma definição e duas chamadas.
A prévia de Emitir para CriarPedido junto com Situacao.Aprovado para
Aceito identificou sete locais, incomplete=true e runtime-tag-changes.
As três buscas tiveram saída idêntica byte a byte e as três prévias
também, incluindo planId. Nenhuma alteração foi aplicada nesse ensaio.

**Critério de saída.** Comparar reconstrução limpa, índice incremental,
consultas paralelas e ordens de conclusão diferentes. Repetir em cópias
sob caminhos distintos, testar homônimos, perfis condicionais, alteração
de CH entre plano e aplicação, falha durante gravação e conflito entre
dois agentes. Medir p50 e p95 a frio e a quente, tamanho da resposta e
número de consultas até uma decisão. A repetibilidade do motor vale para
entradas iguais. A seleção de intenções pela IA continua fora dessa garantia.

### D1.2 — Escopo por origem do operador

Ver [seção 73 do diário](identity.md). Preservar o controle do usuário
sobre quais PRGs e CHs são da aplicação. Testar em separado biblioteca
pré-compilada, cabeçalho de terceiros, código da aplicação capturado
como argumento e o módulo de primitivas. Avaliar integração ao hbmk2
e separação das políticas para igualdade exata e comparação parcial.
Não deduzir que uma dependência é da aplicação por ter sido incluída.

### A1.1 — Índice acessível a ferramentas em Harbour

Avaliar o uso de [hbsqlit3](../../contrib/hbsqlit3) para ler o índice
SQLite de uma ferramenta escrita em Harbour. Medir tempo de abertura,
consultas e validação de versão e snapshot. Manter o compilador
independente desse backend. O índice deve continuar reconstruível.
