"""Regressão: lesson.html não pode renderizar lesson.content com safe cru."""

from pathlib import Path

from projects.content_renderer import render_content

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "lesson.html"


def test_lesson_template_usa_markdown_sanitizado():
    texto = TEMPLATE.read_text(encoding="utf-8")
    assert "{{ lesson.content | markdown | safe }}" in texto
    assert "{{ lesson.content | safe }}" not in texto


def test_payload_script_e_onclick_sao_barrados():
    payload = '<script>alert("xss-teste")</script><p onclick="alert(1)">oi</p>'
    resultado = render_content(payload, format_type="markdown")
    assert "<script" not in resultado
    assert "onclick" not in resultado
    assert "oi" in resultado


def test_aula_legitima_preserva_formatacao():
    legitimo = "<h2>Titulo</h2>\n\n<p><strong>negrito</strong> e <code>print(1)</code></p>"
    resultado = render_content(legitimo, format_type="markdown")
    assert "<h2" in resultado and "Titulo</h2>" in resultado
    assert "<strong>negrito</strong>" in resultado
    assert "<code>print(1)</code>" in resultado
