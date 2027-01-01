# Proveniência e limites de autoridade

Base 78242395c5f0ec7f0cb2bbe4654cc3c7418ae86b. Conferir
[autoridade vigente](../hbci/AUTHORITY.md), [inventário anterior](../s3-native-evidence/INVENTORY.md)
e [decisões](DECISIONS.md). O recorte de confiança é local. Nenhuma
entrada de estado ou receita deve vir de terceiro não confiável.

## Cadeia instalada

|Produtor e contrato|Fato utilizado e consumidores|Veto, perda e risco de deriva|
|---|---|---|
|Git, install.py 0.18.0, build.py e integrity, referência externa|Fontes do compilador na revisão 4b1fbdf964b8520ccd3a03d710512e50df682f53, conteúdo do pacote e ferramentas, ABI 16. Verificação antes e depois|O verificador detecta alteração, sem atestar procedência de sua própria referência. Confiar também em Python, sistema, libelf.so.1 e bibliotecas dinâmicas. Revisar patch e GElf ao trocar de distribuição|
|inventory, workspace, hbmk.inspect, hbmk.reviewed e coordinator.invoke|Identidade do perfil, descoberta, arquivos e veto de segurança. Plano e execução usam o evento v1 da tarefa integrada do hbmk2. Armazenados no snapshot, make e native|Filtragem passiva não fornece receita. Descritor na raiz, sem pacotes ou locais automáticos. HBC_Find e HBC_ProcessOne interrompem o produtor privado. Não estendido a HBM, HBX ou múltiplas tarefas. Descritores avaliados exigem revisão prévia|
|Compilador e overlay S3, transport e live|Geração, sessão, receita, relações, proprietário e identidade do símbolo. product.collect confronta plano, replay, dependências, C gerado e recompilação. ABI medida em native.layout|Reuso só com contexto compatível. Rejeitar omissão ou troca de geração. Origem da expressão e da definição são distintas. Sem reconstruir semântica ou nomes ELF|
|GCC e driver.py, eventos 1 e 2|argv, cwd, status, objetos, wrapper e pares de montagem. Protocolo 2 somente na ligação de archive. Controle original e arquivos -MD e --dependency-file consumidos em evidence.execute|Exigir sucesso do processo, paridade S3, eventos, caminhos simples, mesma sequência de entradas comparada antes e durante a montagem e cada archive solicitado presente. Sem resposta @. Os arquivos de dependência não registram todas as buscas negativas, specs, auxiliares ou syscalls|
|archive.members e instrument, ar GNU32, ELF64 LE x86-64 ET_REL via GElf e campos ELF fixos|Leitura do cabeçalho e offsets do índice. Cópia de mesmo comprimento. Identidade pelo caminho, conteúdo, offset da instância, símbolo e seção. Releitura de símbolos, relocações e alocação após alteração local|Sem usar a tabela ar para escolher. Índice validado estruturalmente e preservado, sem assegurar correção semântica de índices arbitrários. Recusar thin, nomes longos ou arquivo incompatível. Membros sem registro elegível ficam sem marca. Fora do escopo objetos hostis ou extensões de link|
|Bubblewrap e GNU ld via GCC|Montagem da cópia no nome original só para o último link. Depfile, ELF ET_DYN, marcadores e contribuições lidos no próprio produto. Controle S3 com marcas diretas testa colisões e paridade dos símbolos não locais e da alocação|Rejeitar divergência global. Confiar na montagem, ferramentas e árvore estáveis. Nota de build-id excluída. Mesmo nome, hash, posição no índice ou igualdade de binários não provam seleção. O produto de controle não é o produto certificado|
|evidence.table e join, archive.resolve e join|Slot do compilador, R_X86_64_64 com addend zero, destino global único, R_X86_64_RELATIVE no endereço da tabela e definição na contribuição. Candidatos limitados às funções observáveis. Em v4 a prova direta tem precedência quando já existe|Marca de base sem definição correspondente não seleciona. Sem marca, extração indeterminada. Etiqueta local sem colisão, valor exato, tamanho e endereço da função. Seção .text ordinária, sem dobra ou transformação de funções. Hipóteses em DECISIONS. Mudanças de ABI exigem novo ensaio|
|project.add_build, SQLite 201, estado 2, receipt.json, product.query|Hash inclui snapshot, payload e entradas. Verificação dos arquivos de estado, artefatos, cópias e originais. Comparação com recibo em disco, geração, perfil e relação. ID contextualizado por build|Rejeitar troca, stale e mistura. Troca coordenada ou alteração restaurada durante a operação excede a confiança local. O registro histórico de queries.context_for_build valida a identidade mas não promove a seleção|
|expression_origin, CLI, product-client.prg e product_guard|product-provider v3 hbmk2_elf_v3 ou v4 hbmk2_archive_v4. Conferir pelo cliente e repetir a página singular na instalação confiável. Exigir kind archive quando esse for o objetivo|Sem origem física por nome de arquivo. Instalação, registro, execução, fluxo e despacho não certificados. Rejeitar páginas parciais, síntese de cliente ou mistura de versões. Não alimentar usos legados, bridge ou observe-link|

## Fiscalização

Os 17 grupos e consumidores 80A–E permanecem sob verificação da
árvore, do índice e dos arquivos novos. Nenhuma nova autorização para
efeitos, tipos ou resolução de classes. Panel, adversarial, presentation
e cuts são controles externos, sem importação pela instalação. O leitor
independente de ELF em panel.py e o fluxo binário de ar p permitem
refutar a projeção. Não participam da consulta. Mensagens históricas
e controles de laboratório anteriores não fornecem decisões S4.

Mudar ferramenta, ABI, caminhos de busca ou estratégia de LTO exige
nova revisão e ensaios de perda. Bloquear automação quando o pacote,
recibo ou os controles positivos não puderem ser verificados. Não
atualizar automaticamente os congelamentos para eliminar uma falha.
