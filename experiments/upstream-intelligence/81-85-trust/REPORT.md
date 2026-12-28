# HBCI · Ciclo 13 · Fronteiras de confiança explícitas

Base `7c75c4d0669c0063ebeee2d5756d9b09aa3df0c4`. Diego declarou
GPT-6.2 Sol, Light e Standard, com execução sem subagentes. Execução encerrada
na etapa 85. O manifesto externo continua opcional e fora da ABI 10.

| Etapa | Aceite | Resultado |
|---|---|---|
| 81 | Completo no recorte | Concessão por raiz, PRG físico, capacidade, perfil e receita. CLI e cliente Harbour reproduziram a mesma concessão física e a recusa de origem macro. Os controles cobrem CH, cliente, aliases, cópia, hard link, duplicata, origem ausente e perfil divergente. |
| 82 | Parcial | Campo e criação de HRB encapsulados. Dois links selecionaram o archive homônimo com a assinatura declarada preservada. O archive alternativo exige revalidação. Interface insuficiente ou provedor efetivo sem evidência recusam a revisão da fronteira. |
| 83 | Parcial | Verificação em execução aceitou 7 e recusou texto. A promessa de resultado numérico pareceu válida com 7 e falhou com `"bad"`. A consulta do consumidor mostra declaração, arquivo e contraexemplo, mantendo a permissão local. |
| 84 | Parcial | Referência, PRIVATE, bloco e RDD produziram efeitos observáveis. O retorno válido da rotina de área coexistiu com a troca de área. Cada caso conserva seu primeiro elo ausente para cobertura de efeitos. |
| 85 | Completo no recorte | Inventário exposto pela CLI. Revogação, alteração de CH, troca de biblioteca e perfil mostram impactos documentados, candidatos e desconhecidos. A reversão restaura a resposta. A avaliação de pragma fica limitada a requisitos de proveniência. |

## Evidências e limites

O exemplo usa somente as fixtures do ciclo. O compilador e o PP oficiais
processam o CH, e a VM executa a macro. No controle, o provedor, o cliente e
a macro devolvem 13. O manifesto concede apenas a capacidade de anotar a
fronteira do PRG registrado. A CLI depende do manifesto escolhido pelo
operador e da origem informada pelo chamador. A identidade local usa
caminho físico, dispositivo, inode e SHA-256 em diretório privado estável.
As dependências de CH e receita vêm do manifesto. Um integrador precisaria
de origem oficial da ocorrência expandida, identificação do produto e
snapshot íntegro antes de consumir a decisão em uma proposta real.

`ReadBoundary` chama FieldPos e FieldGet na área DBFNTX selecionada pela
fixture. O campo existente deu 17 na primeira biblioteca e 18 na segunda.
Campo ausente devolveu NIL em ambas. `MakeBoundary` usa hb_compileFromBuf
com fonte sintética constante e preserva 57 bytes de HRB por sessão. Nenhum
HRB foi carregado. A relação `session.o (HB_FUN_READBOUNDARY)` para
`libboundary.a(provider.o)` é exibida pelo mapa GNU ld. Os hashes do
archive, do executável e do HRB são registrados por variante. A identidade
dos bytes revistos tem alcance diferente da assinatura declarada pelo
programador. O efeito externo do provedor fica desconhecido.

A chamada por referência trocou o conteúdo do argumento para 3. O bloco
retornado preservou o valor lido do PRIVATE interno via parâmetro capturado
e consultou o PRIVATE externo após o retorno. A rotina de área devolveu
1 e mudou a seleção de FIRST para SECOND. O primeiro elo ausente varia
entre destino completo de referências, invocações e células que escapam,
contexto dinâmico de PRIVATE e decisões completas do RDD.

A revogação de `grant-81` atinge diretamente `D-field-1` e `D-hrb-1`.
O consumidor aparece na cadeia documentada. O inventário lista candidatos
a partir das anotações e declara desconhecidas as dependências sem evidência.
A cadeia sintética de 128 nós com ciclo termina por identidade de registro.
A reversão recoloca o manifesto anterior, e o build legado com política
desligada repete a saída da primeira variante.

## Perfis e custo

| Perfil ou receita | Controle |
|---|---|
| linux-gcc-fixture / direct-v1 | Build de archive estático e executável DBFNTX nos produtos v1 e v2. Terceiro build limpo com política desligada. Processos novos para CLI e cliente. |
| ABI 10 / 18 receitas | Mesmos perfis, status e projeções lexicais de 80E, inclusive as duas recusas esperadas. |
| ABI 10 / Make Core | 112 de 112 aceitas e reaproveitadas. 17.412,245 ms a frio e 198,669 ms com reaproveitamento, incluindo o processo. |
| ABI 10 / Make RTL | 74 de 112 elegíveis e aceitas, 38 excluídas pelo perfil, 74 reaproveitadas. 5.517,983 e 40,615 ms internos. |
| 12C privado / split, single, realC, classes | Modos original, off e on exercitados pelo lançador congelado. A instalação limpa da ABI 10 continua separada. |
| Regressão histórica cumulativa | M19 62 de 62. Contrib 15 aceitos, 58 recusados e 1 excluído em 74 descritores, com motivos preservados. Universo de 301 permanece no histórico anterior. Controles de PP, semântica, link gc0–gc3, VM, HRB, armazenamento, distribuição e recuperação concluídos. |
| Controle de adoção / Core, biblioteca, utilitário e aplicação | 11 de 12 na primeira tentativa, com o mesmo denominador e a mesma lacuna de 80E/80J. GetReadVar retorna zero linhas e `authority.class_registration`. |

As medições de laboratório incluem edição de CH até a primeira resposta,
três consultas equivalentes após restauração, builds separados do archive
e do executável, execução isolada e transporte via cliente. Tempos de
processo incluem inicialização, leitura, composição e emissão de JSON,
sem medição individual dessas parcelas. O laboratório não persiste índice
nem executa compilação na consulta. As amostras, pico RSS de filhos, bytes
temporários e tamanhos de resposta estão no JSON. O roteiro histórico acertou 12 de 12. O ponto divergente na instalação atual é
a prova do registro de GetReadVar, retirada da cobertura operacional em 12B.
A regressão 8B não foi
repetida porque a arquitetura instalada permaneceu na ABI 10. Tokens
e créditos ficaram sem medição. [Sessões e custos](results/sessions.json)

O teste de mudança de snapshot da ABI 10 invalidou as dependências
após editar o CH. O build quebrado retornou o diagnóstico E0020 e manteve
a última visão válida como histórica. O protocolo `hbci.trust/1`
acrescenta inventário, cadeia e impacto no laboratório. As consultas da
ABI 10 continuam com o protocolo anterior. [Regressão instalada e controles privados](results/regression.json)

## Reprodução

Na raiz do checkout:

```bash
base="$PWD/experiments/upstream-intelligence"
lab="$base/81-85-trust"
"$lab/reproduce.sh" check
"$lab/reproduce.sh" policy
"$lab/reproduce.sh" all
```

O modo `all` precisa conseguir criar os namespaces de bwrap. A execução
Harbour usa ambiente limpo, bibliotecas de sistema e área temporária
privada. O namespace de rede foi recusado pelo sandbox externo inicial e
funcionou com execução autorizada e isolamento interno. O primeiro build
da fixture recusou a colisão entre PRIVATE e o define do CH. A fixture
corrigida conserva os dois mecanismos e fornece a saída registrada.

Para os controles legados, execute em ambiente que permita bwrap. Os
lançadores usam prefixos descartáveis. A montagem somente leitura da SPEC
histórica atende à verificação da época sem reescrever a raiz.

```bash
for entry in 80a-80e-authority:current 80f-80j-native-authority:native; do
    suite=${entry%:*}
    mode=${entry#*:}
    bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
        --ro-bind "$base/$suite/SPEC.md" "$PWD/SPIKE-MAIN.md" \
        "$base/$suite/reproduce.sh" "$mode"
done
for mode in historical all; do
    bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
        "$base/80a-80e-authority/history.sh" "$mode"
done
```

## Decisão

Manter o protótipo externo. Um pragma futuro só teria valor se a
implementação oficial pudesse reportar unidade física, procedência da
expansão, receita e escopo da concessão. Também teria de demonstrar
compatibilidade com identificadores e PP legados com a política desligada.
A investigação encerra sem fixar sintaxe. Promoção, propagação de garantias
ou mudanças no Core requerem revisão de Diego e evidência oficial
adicional. A tarefa reservada por Codex ficou pendente de sessão
independente. [Dívida priorizada](DEBT.md) · [CLI](USAGE.md) · [cliente Harbour](HARBOUR.md) · [prompt](CODEX.md)
