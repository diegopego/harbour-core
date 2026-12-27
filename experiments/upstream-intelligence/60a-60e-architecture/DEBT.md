# Limitações e próximos critérios de evidência

| Prioridade | Limite | Evidência que falta |
|---|---|---|
| Alta | B replica um subconjunto das regras de pilha e de retorno. Para em ramos, efeitos dinâmicos e instruções desconhecidas | Metadados autoritativos de emissão e testes diferenciais com VM e compilador, incluindo laços, blocos e referências |
| Alta | B observa o P-code final. O ponto anterior registra contagem de funções apenas | Correlacionar expressão antes e depois da redução, intervalos físicos e cadeias PP preservando identidade |
| Alta | Invalidação do CH usa dependência declarada para a fixture e receita privada por perfil | Ler dependências nativas de cada compilação e resolver recursivamente includes, configurações, bibliotecas e mudança de toolchain. Testar concorrência entre sessões e falha de persistência |
| Alta | Prova ELF experimental limitada a GNU/Linux, x86-64, PIE com RELA e mapa GNU ld | Exercitar outros linkers, formatos, LTO, libs dinâmicas e símbolos selecionados pela VM |
| Média | O domínio SCC mede argumento–retorno. A recursão mútua com ramo real fornece uma fronteira; a SCC completa foi exercitada com equações sintéticas | Cobrir a recursão com equações completas vindas do compilador e validar com gabaritos e execução controlada |
| Média | A API pertence ao overlay e o armazenamento de C carrega o payload completo por consulta | Testar acesso por função, cliente Harbour e versão de schema em cargas extensas sem manter cópias integrais de estados em cada snapshot |
| Média | Medição de custo usa consultas em processos novos e projeção estreita | Isolar custo de transporte, algoritmo, processo e linguagem com uma implementação de cobertura mais ampla. Medir um servidor persistente, p95 com amostragem dimensionada e crescimento no Core |
| Futura | Pontos para transformação ficam no desenho | Uma API dedicada exigiria provar preservação de escopo, origens compostas, semântica e compatibilidade. O caminho de observação pode reutilizar identidade e origem |
