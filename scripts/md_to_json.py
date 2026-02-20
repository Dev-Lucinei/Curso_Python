#!/usr/bin/env python3
"""
md_to_json.py — Converte os arquivos Markdown do curso LPIC-1 Shell Script
em lessons.json e exercises.json para o aplicativo web.

Uso:
    python3 scripts/md_to_json.py

Lê:  docs/lpic1-shell/*/theory-*.md e lab-*.md
Gera: projects/data/shell-script/lessons.json
      projects/data/shell-script/exercises.json
"""

import json
import re
import sys
from pathlib import Path

# --- Configuração ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs" / "lpic1-shell"
OUTPUT_LESSONS = PROJECT_ROOT / "projects" / "data" / "shell-script" / "lessons.json"
OUTPUT_EXERCISES = PROJECT_ROOT / "projects" / "data" / "shell-script" / "exercises.json"


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Extrai YAML frontmatter com suporte a listas aninhadas."""
    frontmatter = {}
    body = content

    if not content.startswith("---"):
        return frontmatter, body

    parts = content.split("---", 2)
    if len(parts) < 3:
        return frontmatter, body

    fm_text = parts[1].strip()
    body = parts[2].strip()

    current_key = None

    for line in fm_text.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # List item
        if stripped.startswith("- "):
            if current_key is not None:
                if current_key not in frontmatter:
                    frontmatter[current_key] = []
                val = stripped[2:].strip().strip('"').strip("'")
                if isinstance(frontmatter[current_key], list):
                    frontmatter[current_key].append(val)
            continue

        # Key-value pair
        match = re.match(r"^(\w[\w_]*)\s*:\s*(.*)", stripped)
        if match:
            current_key = match.group(1)
            value = match.group(2).strip()

            if not value:
                # Value will come from list items
                frontmatter[current_key] = []
            elif value.startswith("["):
                # Inline list
                items = re.findall(r'"([^"]*)"', value)
                if not items:
                    items = re.findall(r"'([^']*)'", value)
                frontmatter[current_key] = items
            else:
                # Scalar value
                frontmatter[current_key] = value.strip('"').strip("'")

    return frontmatter, body


def extract_sections(body: str) -> dict:
    """Extrai seções do corpo do Markdown."""
    sections = {}
    current_section = "intro"
    sections[current_section] = []

    for line in body.split("\n"):
        if line.startswith("## "):
            current_section = line[3:].strip().lower()
            sections[current_section] = []
        else:
            if current_section in sections:
                sections[current_section].append(line)

    # Join lines
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def extract_examples(body: str) -> str:
    """Extrai blocos de código como exemplos."""
    code_blocks = []
    in_block = False
    current_block = []

    for line in body.split("\n"):
        if line.strip().startswith("```") and not in_block:
            in_block = True
            current_block = [line]
        elif line.strip().startswith("```") and in_block:
            current_block.append(line)
            code_blocks.append("\n".join(current_block))
            in_block = False
            current_block = []
        elif in_block:
            current_block.append(line)

    # Return first 3 code blocks as examples
    return "\n\n".join(code_blocks[:3]) if code_blocks else ""


def extract_summary(body: str) -> str:
    """Extrai a seção 'Resumo para a Prova' como summary."""
    sections = body.split("## ")
    for section in sections:
        if section.lower().startswith("resumo para a prova") or section.lower().startswith("resumo"):
            lines = section.split("\n")[1:]  # Skip title
            return "\n".join(lines).strip()
    # Fallback: use intro paragraph
    lines = body.split("\n\n")
    for paragraph in lines[:3]:
        clean = paragraph.strip()
        if clean and not clean.startswith("#") and not clean.startswith("```"):
            return clean[:300]
    return ""


def extract_exercises_from_lab(fm: dict, body: str) -> list[dict]:
    """Extrai exercícios de um arquivo lab-*.md."""
    exercises = []
    lesson_id = fm.get("id", "unknown")

    # Split by "## Exercício" or "### Tarefa" headings
    exercise_sections = re.split(r"(?=##\s+Exercício\s+\d|##\s+Parte\s+\d)", body)

    for idx, section in enumerate(exercise_sections):
        if not section.strip():
            continue

        # Get title
        title_match = re.match(r"##\s+(.+)", section.strip())
        title = title_match.group(1).strip() if title_match else f"Exercício {idx + 1}"

        if title.startswith("Objetivo") or title.startswith("Checklist"):
            continue

        # Extract code blocks for solution
        code_blocks = re.findall(r"```bash\n(.*?)```", section, re.DOTALL)

        solution = code_blocks[0].strip() if code_blocks else "# Complete o exercício"

        # Extract description (first paragraph after title)
        desc_lines = []
        for line in section.split("\n")[1:]:
            if line.startswith("```") or line.startswith("##"):
                break
            if line.strip():
                desc_lines.append(line.strip())
        description = " ".join(desc_lines[:3]) if desc_lines else title

        exercises.append(
            {
                "id": f"ex-{lesson_id}-{idx + 1}",
                "lesson_id": lesson_id,
                "title": title,
                "description": description[:200],
                "difficulty": "Intermediário",
                "order": idx + 1,
                "instructions": description,
                "initial_code": "#!/bin/bash\n# Complete o exercício abaixo:\n#\n",
                "solution_code": solution[:500],
                "test_code": "assert output.strip() != '', 'O script deve produzir alguma saída.'",
                "level": "lpic1",
            }
        )

    return exercises


def process_markdown_files() -> tuple[list[dict], list[dict]]:
    """Processa todos os arquivos Markdown e gera lessons e exercises."""
    lessons = []
    exercises = []

    # Scan directories in order
    dirs = sorted(DOCS_DIR.glob("[0-9]*"))

    for dir_path in dirs:
        if not dir_path.is_dir():
            continue

        md_files = sorted(dir_path.glob("*.md"))
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(content)

            if not fm.get("id"):
                print(f"  ⚠️  Sem 'id' no frontmatter: {md_file.name}", file=sys.stderr)
                continue

            # Build lesson object
            lesson = {
                "id": fm.get("id", md_file.stem),
                "course_id": fm.get("course_id", "shell-script"),
                "title": fm.get("title", md_file.stem),
                "order": int(fm.get("order", 0)),
                "description": fm.get("description", ""),
                "learning_objectives": fm.get("learning_objectives", []),
                "key_concepts": fm.get("key_concepts", []),
                "content": body,
                "examples": extract_examples(body),
                "summary": extract_summary(body),
                "estimated_time_minutes": fm.get("estimated_time_minutes", "25"),
            }
            lessons.append(lesson)
            print(f"  ✅ Lição: {lesson['id']} ({md_file.name})")

            # If it's a lab file, extract exercises
            if md_file.name.startswith("lab-"):
                lab_exercises = extract_exercises_from_lab(fm, body)
                exercises.extend(lab_exercises)
                print(f"     → {len(lab_exercises)} exercício(s) extraído(s)")

    # Also process cheat-sheet.md at root level
    cheat_sheet = DOCS_DIR / "cheat-sheet.md"
    if cheat_sheet.exists():
        content = cheat_sheet.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(content)
        if fm.get("id"):
            lesson = {
                "id": fm["id"],
                "course_id": fm.get("course_id", "shell-script"),
                "title": fm.get("title", "Cheat Sheet"),
                "order": int(fm.get("order", 99)),
                "description": fm.get("description", ""),
                "learning_objectives": fm.get("learning_objectives", []),
                "key_concepts": fm.get("key_concepts", []),
                "content": body,
                "examples": extract_examples(body),
                "summary": extract_summary(body),
                "estimated_time_minutes": fm.get("estimated_time_minutes", "15"),
            }
            lessons.append(lesson)
            print(f"  ✅ Lição: {lesson['id']} (cheat-sheet.md)")

    # Sort by order
    lessons.sort(key=lambda x: x["order"])

    return lessons, exercises


def main():
    print("═" * 50)
    print("  Conversor Markdown → JSON (LPIC-1 Shell)")
    print("═" * 50)
    print(f"\n📂 Origem: {DOCS_DIR}")
    print(f"📄 Destino: {OUTPUT_LESSONS}")
    print(f"📄 Destino: {OUTPUT_EXERCISES}\n")

    if not DOCS_DIR.exists():
        print(f"❌ Diretório não encontrado: {DOCS_DIR}", file=sys.stderr)
        sys.exit(1)

    lessons, exercises = process_markdown_files()

    # Write lessons.json
    OUTPUT_LESSONS.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_LESSONS, "w", encoding="utf-8") as f:
        json.dump(lessons, f, ensure_ascii=False, indent=2)
    print(f"\n📦 Gerado: {OUTPUT_LESSONS.name} ({len(lessons)} lições)")

    # Write exercises.json
    with open(OUTPUT_EXERCISES, "w", encoding="utf-8") as f:
        json.dump(exercises, f, ensure_ascii=False, indent=2)
    print(f"📦 Gerado: {OUTPUT_EXERCISES.name} ({len(exercises)} exercícios)")

    print(f"\n{'═' * 50}")
    print("  ✅ Conversão concluída!")
    print(f"{'═' * 50}")


if __name__ == "__main__":
    main()
