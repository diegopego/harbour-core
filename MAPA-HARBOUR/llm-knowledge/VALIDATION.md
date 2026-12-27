# Controle do Lote 01
Na pasta do kit rode `python3 verificar.py ..`. Depois, dentro de llm-knowledge, rode `python3 -B validar.py`. A segunda etapa repete a primeira e atualiza [cobertura por pasta](_audit/cobertura.tsv), contando arquivos diretos. O perfil fixa a ordem TSV, estados e fronteira deste lote. Preserve esta versão antes de adaptar a fronteira em lote autorizado.

Confere identidades, âncoras primárias de arquivo inteiro por contagem de linhas, dependências com hash, entradas únicas, índices físicos e links Markdown simples. Os URLs Git são resolvidos contra a árvore local. Não testa disponibilidade HTTP. Exercita cinco cópias independentes em memória com remoção, duplicação por substituição, troca de blob, retirada de evidência e perda das dependências. Qualquer aceitação indevida falha.

A inspeção semântica é dirigida por símbolos, receitas e comparação de dados. Não é leitura exaustiva de cada linha, certificação de todos os ramos ou revisão independente. As relações são referências selecionadas, sem garantia de fechamento transitivo. Intervalos integrais identificam a unidade consultada, não a extensão da leitura.

Resultado final — 66 entradas em 15 pastas com arquivos atribuídos, mais dois índices intermediários. Os cinco casos negativos foram rejeitados. A primeira passagem detectou links ainda sem destino. A geração da cobertura passou a preceder a conferência dos links. A contagem automática corrigiu a estimativa inicial de índices de 16 para 17.
