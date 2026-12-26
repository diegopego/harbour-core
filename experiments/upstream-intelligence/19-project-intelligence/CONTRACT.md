# Contrato

## Identidades e atualidade

O banco `index.sqlite` usa `user_version=190` e esquema de projeto 1.
Cada membro aponta por FK à geração, unidade e perfil publicados pelo
validador local. O perfil é digest da receita. A visão identifica um
projeto e uma seleção de receitas por membro. IDs opacos são locais à
área. Posições usam linha e coluna base 1 em bytes e intervalo base 0,
semiaberto. Uma localização em JSON compacto é
`[arquivo, linha, coluna, início, fim]`.

A reserva antecede a coleta. A geração local é publicada com `BEGIN
IMMEDIATE`, validação de selo, revisão, estado, dependências e ordem.
A publicação do snapshot usa outra transação que confere reserva mais
recente, ponteiros e validade das gerações, e escreve os membros e o
ponteiro juntos. Uma interrupção pode deixar fatos locais válidos e
reservas sem snapshot. A visão anterior continua endereçável. Um snapshot
idêntico reutiliza o ID publicado. Uma geração ou snapshot tardio com
reserva ultrapassada é recusado.

`atual` indica que os membros aceitos passaram pela revalidação.
`desatualizado` suspende a projeção das relações. `histórico` é
pinned explicitamente. `desconhecido` indica ausência de snapshot.
Ler SQLite usa um snapshot de transação. Leituras de arquivos são
individuais, com uma janela após a verificação.

## Resolução

| Estado | Evidência |
| --- | --- |
| local_compiler | Símbolo e associação local nativa confirmados pelo compilador |
| external_candidate | Uma rotina pública observada em outra unidade |
| external_ambiguous | Mais de uma rotina pública candidata |
| external_unresolved | Nenhum candidato público conhecido no recorte |
| runtime_dependent | O compilador emitiu entrada adiada |
| local_native_entry | Entrada local emitida, sem associação a rotina Harbour |
| link.selection | Mapa, trace e símbolo final sustentam o provedor naquele link |

`kind=call` e `kind=function_ref` são operações distintas. A inversa
por ID inclui usos que têm o símbolo como candidato e conserva o estado
em cada ocorrência. STATICs só surgem como destino por associação da
própria unidade. O ID de seleção de build é obrigatório para anexar
qualquer resposta do linker em `uses --build`. O wrapper C e as chamadas
C internas têm arestas separadas. Com `--history`, a seleção
documenta o link passado. Sem histórico, entradas divergentes ocultam
a seleção e marcam a evidência desatualizada.

## Evidência

- `build_real_capturado` identifica o comando realmente executado pelo Make
  no recorte revisado. `argv_e_cwd_observados` atesta a fronteira capturada.
  Contextos externos ao recorte permanecem desconhecidos. Arquivos de
  resposta identificam contexto incompleto e o replay dessa forma se abstém.
- `receita_experimental_reproduzida` identifica o replay de opções observadas
  ou o ensaio C/link do experimento. `invocação direta` identifica a receita
  parametrizada pelo operador.
- Fatos Harbour continuam em sua geração local se apenas uma evidência C
  divergir. O build guarda os hashes de entradas, objetos, dependências
  abertas via depfile, archives, produtos de link e ferramentas observadas.
- Mensagens preservam seletor, proprietário, slot e origem quando disponível.
  `classes` mostra construção candidata ou código de registro nativo
  originado em `hbclass.ch`, com alvo da referência quando observado.
  `dynamic_target` permanece nulo.
- O índice local conserva definições, ausências de PP, capturas, escopos,
  acessos, eventos de operação, origens indiretas e lacunas. A proveniência
  do projeto abre os dados consolidados sob demanda.

## Paginação

Use `limit` de 1 a 100 e `offset` inteiro. `observed`, `returned` e
`next_offset` descrevem a própria consulta, incluindo seu filtro.
Use `--expect-snapshot` na continuação para detectar troca de visão.
A ausência de resultados descreve evidência observada e cobertura
parcial. A consulta retorna metadados de módulos referidos na página.
`--details` pode abrir registros nativos extensos, especialmente o
grafo PP e contextos de link.
