# Previsões, oráculo e critérios

Base de scripts abd5f5de3a4404c1d5bb518cf8b24d1404f88d5e e base C
d91a5b913ce46a6aa37274e9e31f2e374cfb1f02. Mesmo compilador, perfil, entrada,
Bison e flags para o controle e a sonda.

| Caso e intervalo | Ocorrências esperadas | Oráculo e previsão |
| --- | ---: | --- |
| E1 app IIF | 1 | PPO mostra chamada, execução retorna 1. A sessão perde o uso. B recupera origem candidata. P1 comprova categoria sintática. |
| E3 leaf.ch default | 2 | app resolve service pública. other resolve Worker estática local. Execução distingue w de s. |
| E4 TWICE app | 2 | PPO e execução mostram duas chamadas no mesmo intervalo físico. |
| E5 edit.prg | 2 versões | Compilador rejeita candidato. Base e módulo intacto seguem consultáveis. Correção converge com cache frio. |
| E9 dynamic | 1 direta e 1 dinâmica | Build nativo, argv Worker e NextWorker, apply e undo. Nome externo antigo falha após renomear. |
| E10 N | 1 captura | Inserção muda ID. Vínculo no mesmo stream aponta para declaração do mesmo snapshot. |
| E11 profile.ch | 1 por perfil | PPO tem o mesmo uso. A flag introduz estática que tem precedência sobre a pública. |
| Novo 1 | 1 eliminada e 2 emitidas | IIF do módulo local, chamada local e chamada externa. PPO, HRB e execução distinguem destinos. |
| Novo 2 | chamada e captura descartadas | IIF com bloco capturando n, comparação com versão sem ramo. P1 deve ver chamada mesmo se o bloco não persistir. |
| Novo 3 | 1 sintética | Regra usa dois fragmentos, PPO mostra Worker. Origem simples não certifica edição dos fragmentos. |
| Novo 4 | 2 por versão | Mudança na folha afeta ambos os módulos. Reconstrução fria e reversão conferem estado e destinos. |
| Negativos | 0 chamadas | Comentário, string, variável homônima e condicional inativa. |

Reservas após estabilizar a interface: byteColumn após acento em CRLF e
dois projetos com sessões simultâneas e mesmo nome de módulo. Uso de oráculo
compartilhado: a sessão, o adaptador e o índice podem ler a mesma emissão.
Comparações entre eles avaliam cobertura do consumidor, não correção
independente. PPO, HRB e execução dão controles separados, sujeitos ao
mesmo compilador. Ausência de evento, isoladamente, não prova eliminação.
Um único vínculo falso, mudança do checkout, perfil trocado ou alteração
de saída com o observador refuta a variante para a finalidade correspondente.
Incremental deve coincidir com execução de cache vazio.

Medir separadamente preparo, consulta quente, atualização e análise fria,
com mediana e n, mais pico RSS, bytes JSONL e comparação com buscas dirigidas.
Para vínculos, contar provados, errados, candidatos/ambíguos e ausentes por
ocorrência esperada. Para paridade, comparar HRB cru, saída diagnóstica e
eventos originais. Procurar primeiro a perda que P1 distingue e limitar a
extensão a um campo seletivo ou registrar por que ainda não foi possível.

A contagem diferencial fixa 14 ocorrências de rotina. E5, E10 e Novo 4
têm seus próprios oráculos de diagnóstico, identidade e recompilação. O
caso sintético tem dois usos de `Work` e `er`, um no ramo descartado e
outro em uma chamada emitida. O oráculo espera uma emissão para ambos
os candidatos em conjunto e exige identidade de uma ocorrência para
atribuir a emissão a um par de fragmentos. Os casos reservados usaram
CRLF com UTF-8 multibyte e declarações lexicais homônimas por posição.
O executor conhecia as previsões e montou as fixtures. A saída do
compilador real e a aceitação desses casos ainda não haviam sido checadas.
