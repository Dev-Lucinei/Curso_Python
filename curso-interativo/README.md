# Curso Interativo de Python (versão interativa local)

Coluna vertical colapsável de capítulos e aprendizagem leve por
**subtópicos**: cada capítulo é uma sequência de doses curtas (391 no total) —
ideia central em poucas linhas, vídeo do subtópico logo abaixo quando há
(87 vídeos mapeados), microinteração imediata com feedback (toque rápido,
verdadeiro/falso, lacuna, previsão, ordenar passos) e check de avanço, com
progresso por subtópico salvo no navegador e retomada onde parou. O conteúdo
integral de cada aula continua em "Aprofundar" dentro do subtópico. Estações:
Aquecimento, Subtópicos, Mapa, Cenário, Laboratório, Quiz de saída, Checklist. Conteúdo: as 139 aulas e 219 exercícios
originais do Curso_Python reorganizados em 30 capítulos (+45 laboratórios
gerados para aulas sem exercício — ver `../LACUNAS.md`), 87 vídeos verificados
(28 do @cursoemvideo/Guanabara no básico/POO/Git/MySQL, 59 PT-BR curados).

## Rodar
```bash
python3 ../scripts/build_interativo.py   # regenera src/dados.json (opcional)
bun install
bun run build
python3 servir.py                        # http://127.0.0.1:8767
```
Requer Bun. O app Flask original em `../projects/` continua intacto.
