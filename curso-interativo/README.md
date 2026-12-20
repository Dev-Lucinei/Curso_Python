# Curso Interativo de Python (versão interativa local)

Mesma estrutura do curso de arquitetura de IA: coluna vertical colapsável de
capítulos, 8 estações por capítulo, bloco por vídeo, laboratório corrigido,
progresso salvo no navegador. Conteúdo: as 139 aulas e 219 exercícios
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
