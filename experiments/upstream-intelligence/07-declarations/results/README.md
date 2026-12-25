# Dados publicados

[observations.json](observations.json) reúne os provedores de ligação,
hashes e versões, paridade dos canais públicos, retornos do PP por
perfil, controles e registros. `function_adds` contém entradas da ação
ou do driver. `registrations` contém tentativas e resultados, incluindo
campos nativos no instante de registro. `add_id` liga uma tentativa
à entrada síncrona correspondente quando ela existe. `pp` contém
a sequência nativa, nomes e evidência de cadeia. `origin` contém
a classe e chave física conferida. A promoção tardia e o auxiliar
de inicialização usam os nomes dos pontos nativos observados.

[repeat.json](repeat.json) registra a igualdade entre duas rodadas, o
hash de cada JSON lógico serializado em formato compacto e a contagem
de arquivos ignorados conferidos. Cada canal é medido em bytes e
SHA-256, com `null` para produto ausente. Os logs laterais e os
produtos executáveis são temporários.
