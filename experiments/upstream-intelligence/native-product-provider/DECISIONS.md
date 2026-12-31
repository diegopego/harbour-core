# N6.2 · Evidência

Inspeção de 15-harbour-c (Alert), R3/R5 via git show cc9d65c54704631b1088dc7c2d7b62f67f3b445b,
native-registration e fontes do runtime. Trust compara bytes oferecidos.
call_relations.describe prova relações locais e publica candidatos de
project.relation_rows. No caso 755, invoke F, pFunc e table_owner da mesma
coleta alcançam a função estática. Não há tal identidade externa.
hbmk.capture_plan usa traceonly e hbmk.replay valida a unidade.
bridge.investigate recompila C, adiciona driver e chama gcc, mesmo com
--from-hbmk-plan. builds guarda o ensaio, uses --build já mostra escolha
e candidatos por slot. replay_changes religa para verificar atualidade.
Falta ligação do produto solicitado com seus archives de projeto.

Ensaio N4 two, hbmk2 -trace -workdir privado -ldflag=-Wl,-Map,...,--trace-symbol=HB_FUN_MYFUNC1
mostrou referência de middle.o e definição libtwo.a(other.o). A versão
do compilador embutido r2612110204 difere de r2612232314 no comentário
do C observado. Exigir concordância via GCC e objeto real. Reusar
native.layout/table/link_claim no recorte U01. Clang verifica a entrada
C, GCC e readelf a relocação. GNU ld decide. Não executar a linha de
trace. Recusar leitura dinâmica, contribuição duvidosa e prova só por
extração. Sem GDB ou inferência do comportamento da VM.

## Implementação adotada

Registrar a decisão na própria construção, sem wrapper de linker.
hbmk2 -trace e -MD preservam comandos e dependências GCC. Confrontar
a invocação Harbour e os HBC processados com o plano. Recompilar o C
do índice com os flags validados apenas para obter a lista de símbolos
indefinidos e comparar bytes. GCC -E -P permite comparar o conteúdo
sem o comentário de versão. Exigir também identidade binária do objeto
e consultar a tabela no objeto real. Não há promessa de equivalência
geral entre compilações por coincidência de saída.

O elo crítico em product.definition exige referência do consumidor,
uma definição segundo GNU ld, LOAD, contribuição no mapa, endereço,
tamanho, seção, vínculo global e símbolo no ELF. Para archive exige
formato normal e membro inequívoco. O recibo de project.add_build
abrange o payload e hashes das entradas, inclusive mapa, diagnóstico,
arquivo e membro extraído. A consulta revalida esse conjunto e o plano
e usa a identidade da seleção C dentro da geração. Guardar um ELF sem
esses artefatos perde a atribuição. A projeção não confere origem
física à implementação. O mesmo commit não altera o overlay oficial.

Inspecionados mecanismos anteriores e exercitados GCC, Clang, nm,
readelf, ar, objdump, objcopy e GNU ld. --cref, comparação opaca das
seções e nm no produto final são controles externos. Uma biblioteca
dinâmica pode exigir decisão posterior do carregador. Mesmo após uma
ligação estática a VM pode alterar a resolução. Só as sessões sintéticas
herdadas de N5 observam instalação e entrada no corpo.
