# Decisões e auditoria de operacionalização

| Componente no Marco 19 | Decisão para o hbci |
| --- | --- |
| Patch do compilador e build com caminhos calculados pelo local do spike | Distribuir um único patch direto e receber explicitamente o checkout de construção. Fixar a revisão oficial e registrar as ferramentas. |
| Eventos TSV selados e validação de produto, entrada, posições e reservas | Preservar protocolo e validador juntos. Materializar fluxos em área privada e descartar após ingestão. |
| SQLite por área, esquema sem migração | Versão explícita e regeneração controlada. Conservar gerações lidas por snapshot. |
| Lista scale.json, receitas diretas e captura Make de dez objetos RTL | Descoberta por diretório selecionado ou Make oficial revisado. Comandos observados têm origem distinta de perfis diretos. |
| CLI intramódulo separada da CLI de projeto | Uma interface, JSON com metadados compartilhados, identidades opacas e proveniência opcional. |
| Revalidação por membro, inclusive compilador e CH compartilhados | Compartilhar validações dentro da mesma passagem e manter revalidação independente antes da publicação. |
| Proveniência completa aberta para toda relação percorrida | Usar filtros SQL cedo e persistir propriedades nativas necessárias para a projeção comum. |
| Adaptador C/ELF dependente do checkout do spike | Receber checkout e bibliotecas explicitamente. Verificar resolução C via toolchain antes de reafirmar atualidade. |
| Testes 18B/19 importáveis do checkout | Conservar a referência de testes históricos no reprodutor. A instalação carrega exclusivamente código consolidado. |
- O perfil Make mantém a modalidade compacta implícita das regras oficiais dos módulos fora do RTL. O replay verifica o modo efetivamente observado pelo compilador.
- A tabela hash de sites usa apenas identidade nativa de token. IDs, ordem de eventos, regras, produtos e selos permanecem byte a byte comparáveis nos cinco PRGs medidos.
- Um snapshot atual requer coerência de HEAD, descoberta, perfil e release. Mudanças sem alteração de receita nem documentos podem publicar outra visão reaproveitando gerações.
- A unidade C do ensaio é compilada após duas leituras de dependências. A consulta atual repete GCC e GNU ld e conserva a prova histórica mesmo quando o contexto atual diverge.
