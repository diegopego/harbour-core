# Gabaritos de manutenção

O reprodutor abre a CLI instalada em processos separados. Os gabaritos
das fixtures derivam dos fontes independentes escritos para o teste.
Para o Core, as posições em `tgetlist.prg` e os wrappers C foram
conferidos nos fontes oficiais. O ensaio C exige evidência do objeto
e do linker. As medições de comando e saída estão em
[operational.json](results/operational.json), com raízes normalizadas.

| Pergunta | Consulta | Gabarito |
| --- | --- | --- |
| Declaração em uso de variável | `definition --at a.prg 8 7` | `NCOUNT` declarado em `a.prg:4:10` |
| Referências à mesma declaração | `references --id ID` | Linhas 5, 8 e 10 de `a.prg`; a inicialização está na declaração |
| Captura de variável | `captures --name NCOUNT` | Um bloco de `a.prg` captura a declaração da linha 4 |
| STATIC homônimas | `definition --name LocalOnly` | Duas opções; a chamada de `b.prg:4` liga à função da linha 6 do mesmo PRG |
| Quem usa Beta | `callers --name Beta` | Duas ocorrências em `a.prg`, com `function_ref` e `call`; ambas candidatas externas |
| Destino adiado reservado | `uses --name ReservedRuntime` | `runtime_dependent` pelo `DYNAMIC` de `independent.prg` |
| CH compartilhado | `dependencies --unit a.prg`, `impact --unit shared.ch` | Duas entradas no PRG e dois dependentes do CH |
| Estado após edição | Editar `shared.ch` e consultar `callers --name Beta` | `stale`; após `update`, duas coletas e um reaproveitamento |
| Recusa | Indexar fixture com parâmetro incompleto e usar `status --unit bad.prg` | Unidade recusada, preservando o relatório de cobertura parcial |
| História | `references --id ID --snapshot 1` | Mesmo ID e referências históricas |
| Seletor em tgetlist | `messages --unit src/rtl/tgetlist.prg --name SETTLE` | Duas posições físicas e despacho em aberto |
| Registro de método | `classes --unit src/rtl/tgetlist.prg` | Construção candidata e código de registro originado em `hbclass.ch` |
| Alert Harbour/C | `uses --unit src/rtl/alert.prg --name hb_ColorIndex --build ID` e o mesmo para `hb_gtAlert` | Dois usos por nome, com provedor C em `colorind.c` e `gtfunc.c` no ensaio |
| Header C prioritário reservado | Repetir a consulta após criar `hbapi.h` num diretório de busca observado | Build desatualizado, fatos Harbour atuais, prova disponível no snapshot histórico |

A bateria histórica é executada com o observador consolidado do Marco 20.
Ela verifica também ordem de archives, C embutido, recursão cruzada,
controles de transporte e paridade do compilador. Os testes instalados
acrescentam concorrência, interrupção, versão incompatível, integridade,
desinstalação e a separação entre prefixo e projeto.
