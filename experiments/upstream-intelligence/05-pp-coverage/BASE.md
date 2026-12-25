# Base e proveniência

O checkout atual passou de `experiment/upstream-04-pp-literals` para
`experiment/upstream-05-pp-coverage` a partir de
`ef7657e4099db581cb578671edbf6f893fb3a76f`. A ponta de 04 foi confirmada
no fork antes da coleta. A especificação já estava no índice. A última
instrução de Diego pediu também o commit do arquivo da raiz. Os bytes
de `SPIKE-MAIN.md` e `SPEC.md` coincidem, com SHA-256
`6148d66b43f730259fc44007c789ae06a0158bcb9b603ccd76ffb78fca798d88`.
[Base publicada](https://github.com/diegopego/harbour-core/tree/ef7657e4099db581cb578671edbf6f893fb3a76f)

Os arquivos rastreados de `src`, `include` e `config` coincidiram com o
controle Harbour em `4b1fbdf964b8520ccd3a03d710512e50df682f53`.
`ppcore.c` tem blob Git `5b1f289969edac54abda5c79405cea4c806b25e7` e
SHA-256 `c3934c7ad97217b4f9dbf9c1eb689ac9b58317c7825e7c49e0c3464029591289`.
A reprodução compila o núcleo oficial e os núcleos instrumentados
isoladamente. GCC 13.3.0 usou `-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`
nos núcleos e `-std=c99` no cliente. Os clientes ligam
`libhbpp.a`, `libhbnortl.a`, `libhbcommon.a`, `libm` e `librt`.
O mapa e `--trace-symbol=hb_pp_tokenGet` verificam a origem do símbolo.
[Controle oficial](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c) · [Hashes e provedores](results/observations.json)

O Harbour local declara 3.2.1dev (`r2612110204`). O hbmk2 e as
bibliotecas existentes foram reutilizados, junto com `hbverbld.h`.
Os hashes são dos insumos locais. A revisão declarada antecede a dos
fontes de controle e as flags originais dos objetos reutilizados são
desconhecidas. O compilador de referência usa
`-q0 -n -p -p+ -gc3`, includes e defines por configuração. As execuções
de fixtures usam hbmk2 com `-quiet -gtstd` e build temporário. A sonda
usa regras embutidas, defines dinâmicos e somente os defines de perfil
registrados, sem extensão de regras. [Metadados](results/observations.json)

Cada reprodução usa diretório privado sob `/tmp/hb-up05.*`, com
limpeza por trap e bytecode Python desativado. A guarda do Upstream 04
confere HEAD, índice, status, conteúdo dos arquivos rastreados e
locais e o inventário dos ignorados durante cada execução. Os patches,
a sonda, os verificadores e as fixtures de 02 a 04 são lidos por
referência. O único fonte do Core copiado é `ppcore.c`, para aplicar
os patches com fuzz zero. A revisão agregada de uma configuração é o
SHA-256 da representação Python do mapa ordenado caminho → SHA-256.
No buffer é o hash dos próprios bytes. A inversa usa o hash do arquivo
específico.

Configuração declarada pelo operador — GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
