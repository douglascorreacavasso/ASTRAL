# Relógio civil e UTC — candidato 31/12/2026

Preserva ASTRAL 5.7.1, interface e efemérides. O texto de fuso histórico
passa a mostrar a data UTC além da hora, incluindo a mudança de dia. A
formatação evita minutos 60 e conserva segundos de deslocamentos antigos.
Uma hora civil inexistente na transição de verão fica explicitamente estimada,
sem inventar o intervalo de verão; a escolha matemática original é preservada.
A hora repetida mantém o deslocamento padrão e aviso.

Testes locais com a tabela real de fusos do repositório e registros fictícios:
base 1/8, candidato 8/8. `python testes/test_fuso_historico_utc.py -v`.
Este método é usado pela consulta de fuso no app_api e por dados.calcular_mapa.
Verificação direta do método (Linux); Windows, interface nativa, installer e
dados pessoais não testados nem modificados. Nenhuma afirmação de previsão.
