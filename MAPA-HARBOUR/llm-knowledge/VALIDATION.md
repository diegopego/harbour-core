# Validação do mapa

Execute `python3 verificar.py ..` em MAPA-HARBOUR e `python3 -B validar.py` em llm-knowledge. Sem argumentos novos. O segundo comando repete a conferência do inventário, valida o mapa e roda os testes. Só depois substitui atomicamente a [cobertura por pasta](_audit/cobertura.tsv). Cada linha conta arquivos diretos. Se a execução falhar, a tabela anterior representa a última validação bem-sucedida.

## Fronteira e resultado

O teto autorizado é o lote 01, definido por `AUTHORIZED_LOT` em [_audit/controle.py](_audit/controle.py). Só alterar com autorização explícita. Conforme a seção Unidade de trabalho do plano, tomam-se do TSV os primeiros cinco blocos por lote acumulado, até B172. A linha única de fronteira em [PROGRESS](PROGRESS.md) declara o último bloco completo. O conjunto de caminhos descritos deve coincidir exatamente com o prefixo declarado dentro do teto. Os demais registros continuam pendentes. A presença de uma descrição não amplia o teto.

Na rodada de manutenção, foram reconciliados 3.840 arquivos, 172 microblocos e 299 pastas com a raiz. B001–B005 somam 66 inspeções dirigidas com descrição e autorrevisão, 17 índices físicos, zero registros promovidos a revisado e 3.774 pendentes. O [parecer externo](_audit/revisao-b0467353c0.md) registra separadamente a revisão e o escopo examinados.

## Evidência e classificação

O verificador compara a árvore Git da revisão fixa com o TSV. O validador confere ordem, unicidade, caminho, bloco e blob do manifesto. Para cada leitura, obtém bytes com git cat-file e reconstrói a identidade Git com cabeçalho de blob e tamanho antes de interpretar o conteúdo.

Os 66 textos registram `type=text` e `encoding=utf-8`. Para referências com linhas em pendentes, o registro auxiliar EXTERNAL_ENCODINGS identifica a codificação. Falhas de decodificação exigem classificação explícita. A evidência integral permanece obrigatória. Aceitam-se também fragmentos como `#L8` e `#L8-L10`, com revisão, caminho, ordem e limites conferidos. Cada intervalo da entrada integra evidence. Dependências usam só o caminho e o blob de outras fontes. As decisões de [pkg_dynl.hbm e hbmk2.prg](utils/hbmk2/README.md) têm intervalos obrigatórios, também ligados ao [item 3 do fluxo](utils/hbmk2/_details/hbmk2.prg/fluxo.md) para o filtro incremental.

A [amostra binária](_audit/binarios.json) registra tipo, tamanho em bytes, blob e link integral sem linhas. Os sete arquivos têm assinatura MZ e os três de OS/2 também apresentam LX no deslocamento indicado pelo cabeçalho. O consumidor verificável é config/globsh.mk, blob `793739fdedaaa05b9b609c8901437b2ca1800c06`. As escolhas dependem de HB_SHELL.

- [DOS, linhas 185–202](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/globsh.mk#L185-L202) associa dosrm a RM e RDP, doscp a CP, dosmkdir a MD e MDP e dosecho a ECHO.
- [OS/2, linhas 135–151](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/globsh.mk#L135-L151) associa os2rm, os2cp e os2mkdir às operações correspondentes. ECHO usa echo. O comentário distingue as barras aceitas pelas ferramentas.

A receita usa TOOL_DIR e nomes sem extensão. A leitura não confirma a resolução em uma máquina, o produtor exato, a compatibilidade ou o funcionamento. Nenhum binário foi executado. A amostra fica fora da cobertura.

## Testes reproduzíveis

[_audit/testes.py](_audit/testes.py) projeta B001–B005 em memória, preservando as seções originais das pastas compartilhadas. A regressão passa antes e depois de simular B006–B010 com 25, 25, 25, 25 e 8 registros. A simulação usa textos sintéticos Latin-1 e a amostra binária, rejeita B010 sob o teto real e aceita 174 descritos e 3.666 pendentes sob o teto simulado. Não grava essas entradas.

As 14 mutações isoladas foram rejeitadas pelo motivo esperado. Cobrem remoção, duplicação, blob incorreto, perda de evidência integral ou adicional, perda de dependências, seção só com links, destino local ausente, promoção de pendente, fronteira indevida, intervalo invertido ou excessivo, linha zero e revisão errada. Passaram ainda a âncora simples adicional, a leitura estrita de Latin-1, os sete binários e a rejeição de linhas em binários, bytes divergentes e UTF-8 inválido. Uma falha induzida preservou a tabela anterior em diretório temporário.

A validação cobre a estrutura e links Markdown simples. Não verifica disponibilidade HTTP, completude semântica, fechamento transitivo de dependências ou resultados de execução. Intervalos integrais identificam a unidade consultada e não medem a extensão da leitura.
