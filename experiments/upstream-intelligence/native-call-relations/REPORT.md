# N4 · Relações de chamadas no HBCI 0.13.0

[Instalação e uso em PRG inédito](../hbci/CALL-RELATIONS.md) ·
[Autoridade](PROOF.md) · [Progresso](PROGRESS.md) · [Especificação](SPEC.md)

## Três veredictos

**Dentro de uma unidade, mínimo estrutural atingido.** A CLI instalada
e o cliente Harbour consultaram as duas chamadas encadeadas de funções
STATIC por posição e por ID, inclusive em fonte criada depois do
congelamento. [Respostas e identidades](results/blind.json), chaves
chain e unseen. No exemplo de Main, em coordenadas físicas de base 1,

|Chamada|Uso e declaração do argumento|Formal|RETURN do provedor|Consumidor e destino da escrita|
|---|---|---|---|---|
|MyFunc 3:15|b 3:23, declarado 2:10|p 7:25|x 9:11|:= 3:12, a 3:10|
|MyFunc1 8:15|p 8:24, declarado 7:25|p 11:26|+ 12:13, p 12:11 e literal 12:15|:= 8:12, x 8:10|

O p lido no segundo argumento está ligado à primeira declaração formal.
A leitura de x no primeiro retorno e a escrita receptora da segunda
chamada têm o mesmo alvo. Os dois formais homônimos são distintos.
A prova da posição usa a iteração de emissão, o contador de registro
e o slot da declaração, a decisão de quadro e a correspondência oficial
documentada em [PROOF.md](PROOF.md). A consulta não depende do exemplo.
A âncora do uso de a em a + 20 é indireta após expansão de ?. A relação
inversa preserva o vínculo e o pai, com site nulo e origem do PP.

**Entre unidades, parcial.** Em [quatro planos hbmk2](results/multi.json)
houve 3, 4, 2 e 2 replays validados. Em três PRGs as duas chamadas
mantiveram um candidato cada. A inclusão de uma segunda folha homônima
deu dois candidatos para a chamada intermediária. Esse plano conflitante
só foi indexado. Nas variantes com duas bibliotecas compilamos arquivos
.a com a mesma assinatura e corpos diferentes. Mudamos a biblioteca em
choice.hbc. Os hashes dos executáveis mudaram. Nesses dois perfis o
catálogo não tem uma declaração PRG da folha. A consulta não identifica
qual membro foi ligado. Não mostramos associação formal ou retorno de
candidato como fato do chamador. Nenhum desses executáveis foi iniciado.

**Origem de valores, não demonstrada.** A relação estrutural termina
antes da dependência de dados. Falta demonstrar que uma escrita alimentou
uma leitura e qual retorno foi executado. Nenhum resultado calculado
para a cadeia, nenhum valor observado da aplicação, nenhuma inferência
de tipo. Não há seleção geral de produto.

## Cinco etapas

|Etapa|Resultado|
|---|---|
|N4.1|Base b77765113f no fork, SPEC idêntica no primeiro commit 43de8ae955. Corpus e reserva em 945e947ede. [Antes e depois](results/baseline.json) com os mesmos dois destinos locais.|
|N4.2|Overlay privado dae644f11b e correções de cobertura em N4.3. Captura antes da redução, confirmação na emissão, associação do símbolo na tabela e no encerramento.|
|N4.3|Produto fixado em 9c5e849a92e4bfc67f8f7aed21ec5340c7396a28. ABI 15, persistência e revalidação, call-relations, cliente e consulta de origem N3.|
|N4.4|[Desafio](results/blind.json) e [remoções](results/removal.json) concluídos. Revisão por outra sessão pendente.|
|N4.5|[Regressões](results/checks.json), [custos](results/cost.json), instalação e reversão executados. As divergências históricas continuam registradas.|

## Tentativas de falsificação

Após fixar o pacote, challenge.py criou um gabarito fora do ambiente dos
clientes. A montagem esconde experiments e os demais temporários, sem
rede. A mesma CLI atende o cliente. Não contamos concordância entre eles
como oráculo independente. Os testes verificam a identidade completa
dos vínculos, aninhamento e vizinhança, dois chamadores, nomes permutados,
comentário enganoso, valores literais iguais, dois destinos trocados,
mudança exclusiva de retorno, IIf eliminado e chamada em IF falso. Não
atribuímos execução a uma ocorrência emitida. Mudar argumento, folha,
CH ou receita invalidou a consulta. Após update os IDs antigos foram
recusados, mesmo com reutilização do número local de expressão.

A compilação descartável de removal.py desativa antes do contador cada
um dos quatro mecanismos. Nos dois sítios, sem argumento desaparece a
aresta de entrada. Sem formal sobrevive o argumento. Sem retorno ou
consumidor perde-se a respectiva relação. Os produtos de compilação
permaneceram iguais. Em fluxos com contagem e checksum externos refeitos,
perda de evento, dono, token, slot e troca de dois destinos foram
recusados. Também adulteramos separadamente produto, geração, sessão e
posição na persistência. Não há autenticação contra falsificação coordenada.

Em cases.prg o resultado ignorado tem emissão discard. Uma referência
@LocalFn() não é invocação. Omissão e NIL têm marcas diferentes. Excesso,
@a, expansão variádica, bloco e DO com argumento por referência ficam
fora da prova. Não cobrimos todo nó interno, expressão transformada,
operação matemática ou lista sem sítio. O campo inputs é uma observação
da lista e pode incluir o marcador da lista vazia. A expressão de retorno
é a reconhecida na construção. Não há rastreio geral após cópias.

Na [reserva](DISCOVERY.md) 56:7 e no ponto exploratório 51:12 de
savebuff.prg, [as respostas](results/reserve.json) mostram HB_BPEEK,
cSaveScreen e a soma, com duas confirmações de emissão. Falta provedor.
Em 56:7 falta também o pai consumidor no IIf. Exercício realizado nesta
sessão, sem alegar descoberta independente.

## Regressão e custo

[Alvos](results/targets.json) por perfil direto gc0 e hashes das fontes,
[210 edições individuais](results/audit.jsonl). Foram preservados os
destinos, papéis, intervalos e hashes das candidatas e dos diffs.
savebuff 6/18, alert 16/94, adir 18/83 e readkey 1/15 em alvos/edições.
Aplicação de cada diff apenas em arquivo temporário. Nenhum PRG real
alterado. N2B manteve 21 recusas, N2C doze atuais e duas na ABI 12.
O descarte de N3 continua bloqueando a prévia.

Medianas locais em ms de três passagens sequenciais pelos mesmos 25
alvos de N2C, alternando a primeira ABI por passagem. São 75 amostras
por versão. Alert participa da auditoria completa e fica fora dessa
medição. O tempo da prévia é o interno, sem inicialização da CLI.

|Versão|Referência|Desligado|Ligado|Bytes no fluxo|Prévia|
|---|---:|---:|---:|---:|---:|
|N3 ABI 14|1,211|1,099|1,418|50271|68,803|
|N4 ABI 15|1,215|1,110|1,501|58080|70,416|

Diferenças entre medianas de N4 e N3 de 0,083 ms com observação,
7809 bytes e 1,613 ms de prévia. Medidas locais sem garantia estatística.
Tempo de compilação inclui processo e escrita de artefatos. Os hashes da
referência coincidem. No teste unitário de Main, uma coleta por versão
deu 7970 e 10269 bytes, índice em 39,149 e 42,803 ms.

N1 passou com oito declarações por nível, HBP, conflito, supressão e
paridade inclusive entrada inválida. Instalação em prefixos privados,
distribuição, índice antigo stale, reversão para ABI 14 e restauração
da consulta verificadas. Sete controles do congelamento antigo, seis da
autoridade instalada e doze do complemento N4. Adoção 11/12, pendente
registro de GetReadVar. Preservadas as falhas de test_operational.py:193
e runtime_link.py:139 e a divergência de real-gc0. A projeção separada
das 18 receitas, duas inválidas, verificou produtos e isolou as mesmas
diferenças de N3 em FOR EACH e menuto. As demais suítes isoladas
confirmaram M19 62/62, RTL 74/74, Core 112/112, cinco mutações de traço
das fixtures históricas e 226/226 elegíveis em 74 descritores.
As regressões introduzidas e corrigidas estão em PROGRESS.md.

## Reprodução

No checkout com Core construído, ferramentas do guia, bwrap e namespaces
de usuário e rede disponíveis, execute na raiz

```bash
bash experiments/upstream-intelligence/native-call-relations/reproduce.sh
```

O lançador reúne os componentes exercitados separadamente. A área em
/tmp é impressa no início. A instalação e os controles históricos exigem
os commits locais indicados. Use o [guia](../hbci/CALL-RELATIONS.md)
para consultas sem essas matrizes. Modelo, esforço de raciocínio e
velocidade desconhecidos. Sem subagentes. Encerramento em N4.5.
