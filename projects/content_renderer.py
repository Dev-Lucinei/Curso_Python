"""
Módulo para renderização de conteúdo em diferentes formatos.

Este módulo implementa o padrão Strategy para renderização de conteúdo,
seguindo os princípios SOLID:
- Single Responsibility: Cada renderer tem uma responsabilidade específica
- Open/Closed: Fácil extensão para novos formatos sem modificar código existente
- Dependency Inversion: Depende de abstrações, não de implementações concretas
"""

import logging
from abc import ABC, abstractmethod
from html import escape
from html.parser import HTMLParser
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlsplit

import markdown

logger = logging.getLogger(__name__)

# Tags permitidas na saída HTML gerada a partir de Markdown confiável do curso.
# Objetivo: preservar formatação legítima (code/toc/codehilite/tabelas) e bloquear XSS.
_ALLOWED_TAGS = {
    "a",
    "abbr",
    "b",
    "blockquote",
    "br",
    "code",
    "dd",
    "del",
    "details",
    "div",
    "dl",
    "dt",
    "em",
    "figcaption",
    "figure",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "hr",
    "i",
    "img",
    "ins",
    "kbd",
    "li",
    "mark",
    "ol",
    "p",
    "pre",
    "s",
    "samp",
    "span",
    "strong",
    "sub",
    "summary",
    "sup",
    "table",
    "tbody",
    "td",
    "tfoot",
    "th",
    "thead",
    "tr",
    "u",
    "ul",
    "var",
}

# Tags cujo conteúdo interno também deve ser descartado (não apenas a tag).
_DROP_CONTENT_TAGS = {
    "script",
    "style",
    "iframe",
    "object",
    "embed",
    "form",
    "textarea",
    "input",
    "button",
    "select",
    "option",
    "meta",
    "link",
    "base",
    "noscript",
    "template",
}

_VOID_TAGS = {"br", "hr", "img"}

_GLOBAL_ATTRS = {"class", "id", "title"}
_ALLOWED_ATTRS = {
    "a": _GLOBAL_ATTRS | {"href", "name", "target", "rel"},
    "img": _GLOBAL_ATTRS | {"src", "alt", "width", "height"},
    "th": _GLOBAL_ATTRS | {"colspan", "rowspan", "align"},
    "td": _GLOBAL_ATTRS | {"colspan", "rowspan", "align"},
    "ol": _GLOBAL_ATTRS | {"start"},
    "code": _GLOBAL_ATTRS,
    "pre": _GLOBAL_ATTRS,
    "span": _GLOBAL_ATTRS,
    "div": _GLOBAL_ATTRS,
    "p": _GLOBAL_ATTRS,
    "h1": _GLOBAL_ATTRS,
    "h2": _GLOBAL_ATTRS,
    "h3": _GLOBAL_ATTRS,
    "h4": _GLOBAL_ATTRS,
    "h5": _GLOBAL_ATTRS,
    "h6": _GLOBAL_ATTRS,
    "blockquote": _GLOBAL_ATTRS,
    "table": _GLOBAL_ATTRS,
    "thead": _GLOBAL_ATTRS,
    "tbody": _GLOBAL_ATTRS,
    "tfoot": _GLOBAL_ATTRS,
    "tr": _GLOBAL_ATTRS,
    "ul": _GLOBAL_ATTRS,
    "li": _GLOBAL_ATTRS,
    "dl": _GLOBAL_ATTRS,
    "dt": _GLOBAL_ATTRS,
    "dd": _GLOBAL_ATTRS,
    "details": _GLOBAL_ATTRS,
    "summary": _GLOBAL_ATTRS,
}
_SAFE_URL_SCHEMES = {"http", "https", "mailto", ""}


def _is_safe_url(value: str, attr_name: str) -> bool:
    """Valida URL para atributos href/src, bloqueando esquemas perigosos."""
    raw = (value or "").strip()
    if not raw:
        return False
    # Normaliza entidades/whitespace de controle comuns em payloads obfuscados.
    lowered = raw.lower().replace("\x00", "").replace("\x08", "").replace("\x1b", "")
    # Permite âncoras e caminhos relativos.
    if lowered.startswith(("#", "/", "./", "../", "?")):
        return True
    scheme = urlsplit(lowered).scheme
    if scheme in _SAFE_URL_SCHEMES:
        # Bloqueia "javascript:" mesmo sem scheme parseado de forma esperada.
        if lowered.startswith("javascript:") or lowered.startswith("vbscript:"):
            return False
        # data: só seria problemático; mantemos bloqueado por padrão.
        if scheme == "" and ":" in lowered.split("/")[0]:
            # Ex.: javascript:alert(1) sem barra
            return False
        return True
    return False


def _sanitize_attrs(tag: str, attrs: List[Tuple[str, Optional[str]]]) -> str:
    """Filtra atributos perigosos e retorna string segura para inclusão na tag."""
    allowed = _ALLOWED_ATTRS.get(tag, _GLOBAL_ATTRS)
    safe_parts: List[str] = []
    for name, value in attrs:
        if value is None:
            continue
        attr_name = (name or "").lower()
        if attr_name.startswith("on"):
            continue
        if attr_name == "style":
            continue
        if attr_name not in allowed:
            continue
        if attr_name in {"href", "src"} and not _is_safe_url(value, attr_name):
            continue
        # Normaliza target para evitar tabnabbing básico quando usado.
        if attr_name == "target" and value not in {"_blank", "_self", "_parent", "_top"}:
            continue
        safe_parts.append(f' {attr_name}="{escape(value, quote=True)}"')
    # Para links target=_blank, reforça rel seguro quando rel não foi informado.
    attr_names = {n.lower() for n, v in attrs if v is not None}
    if tag == "a" and "target" in attr_names and "rel" not in {n.lower() for n, v in attrs if v is not None}:
        # Só adiciona se target foi aceito (já está em safe_parts) — checagem simples:
        if any(part.startswith(' target="') for part in safe_parts):
            safe_parts.append(' rel="noopener noreferrer"')
    return "".join(safe_parts)


class _HTMLSanitizer(HTMLParser):
    """Sanitizador HTML por allowlist (stdlib) para saída do markdown."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._parts: List[str] = []
        self._drop_stack: List[str] = []

    def _in_drop_mode(self) -> bool:
        return len(self._drop_stack) > 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_name = (tag or "").lower()
        if tag_name in _DROP_CONTENT_TAGS:
            self._drop_stack.append(tag_name)
            return
        if self._in_drop_mode():
            return
        if tag_name not in _ALLOWED_TAGS:
            # Tag desconhecida: remove a tag, mas preserva conteúdo (handlers não rodam aqui).
            logger.debug("Tag HTML removida pela sanitização: <%s>", tag_name)
            return
        attr_str = _sanitize_attrs(tag_name, attrs)
        if tag_name in _VOID_TAGS:
            self._parts.append(f"<{tag_name}{attr_str} />")
        else:
            self._parts.append(f"<{tag_name}{attr_str}>")

    def handle_endtag(self, tag: str) -> None:
        tag_name = (tag or "").lower()
        if self._in_drop_mode():
            if self._drop_stack and self._drop_stack[-1] == tag_name:
                self._drop_stack.pop()
            return
        if tag_name not in _ALLOWED_TAGS or tag_name in _VOID_TAGS:
            return
        self._parts.append(f"</{tag_name}>")

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_name = (tag or "").lower()
        if tag_name in _DROP_CONTENT_TAGS or self._in_drop_mode():
            return
        if tag_name not in _ALLOWED_TAGS:
            return
        attr_str = _sanitize_attrs(tag_name, attrs)
        self._parts.append(f"<{tag_name}{attr_str} />")

    def handle_data(self, data: str) -> None:
        if self._in_drop_mode():
            return
        self._parts.append(escape(data, quote=False))

    def handle_entityref(self, name: str) -> None:
        if self._in_drop_mode():
            return
        self._parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._in_drop_mode():
            return
        self._parts.append(f"&#{name};")

    def handle_comment(self, data: str) -> None:
        # Comentários HTML não são necessários no conteúdo renderizado.
        return

    def handle_decl(self, decl: str) -> None:
        return

    def handle_pi(self, data: str) -> None:
        return

    def get_html(self) -> str:
        return "".join(self._parts)


def sanitize_html(html_content: str) -> str:
    """Sanitiza HTML com allowlist conservadora (sem dependência externa).

    Remove tags/atributos perigosos (ex.: <script>, on*, javascript:) e preserva
    marcação legítima gerada pelo Markdown (headings com id, codehilite, tabelas).
    """
    if not html_content:
        return ""
    parser = _HTMLSanitizer()
    try:
        parser.feed(html_content)
        parser.close()
        return parser.get_html()
    except Exception as e:
        logger.error(f"Erro ao sanitizar HTML: {e}")
        # Fail-closed: em caso de falha do parser, escapa tudo.
        return escape(html_content, quote=True)


class ContentRenderer(ABC):
    """Interface abstrata para renderizadores de conteúdo."""

    @abstractmethod
    def render(self, content: str) -> str:
        """Renderiza o conteúdo para HTML."""
        pass


class MarkdownRenderer(ContentRenderer):
    """Renderizador de Markdown para HTML."""

    def __init__(self, extensions: Optional[list] = None):
        """
        Inicializa o renderizador de Markdown.

        Args:
            extensions: Lista de extensões do Markdown a serem habilitadas
        """
        self.extensions = extensions or ["codehilite", "fenced_code", "tables", "toc"]

    def render(self, content: str) -> str:
        """
        Renderiza Markdown para HTML.

        Args:
            content: Conteúdo em Markdown

        Returns:
            HTML renderizado

        Raises:
            ValueError: Se o conteúdo for inválido
        """
        if not content:
            return ""

        try:
            rendered = markdown.markdown(content, extensions=self.extensions)
            return sanitize_html(rendered)
        except Exception as e:
            logger.error(f"Erro ao renderizar Markdown: {e}")
            # Fallback: retorna o conteúdo original com escape HTML básico
            return escape(content, quote=True)


class PlainTextRenderer(ContentRenderer):
    """Renderizador de texto simples para HTML."""

    def render(self, content: str) -> str:
        """
        Renderiza texto simples para HTML com quebras de linha preservadas.

        Args:
            content: Conteúdo em texto simples

        Returns:
            HTML renderizado
        """
        if not content:
            return ""

        # Escape HTML e preserva quebras de linha
        escaped = escape(content, quote=True)
        return escaped.replace("\n", "<br>")


class ContentRendererFactory:
    """Factory para criar renderizadores de conteúdo."""

    _renderers: Dict[str, ContentRenderer] = {}

    @classmethod
    def register_renderer(cls, format_type: str, renderer: ContentRenderer) -> None:
        """
        Registra um novo renderizador.

        Args:
            format_type: Tipo do formato (ex: 'markdown', 'plain')
            renderer: Instância do renderizador
        """
        cls._renderers[format_type] = renderer

    @classmethod
    def get_renderer(cls, format_type: str) -> ContentRenderer:
        """
        Obtém um renderizador pelo tipo.

        Args:
            format_type: Tipo do formato

        Returns:
            Renderizador correspondente

        Raises:
            ValueError: Se o tipo não for suportado
        """
        if format_type not in cls._renderers:
            raise ValueError(f"Formato '{format_type}' não suportado")
        return cls._renderers[format_type]

    @classmethod
    def get_supported_formats(cls) -> list:
        """Retorna lista de formatos suportados."""
        return list(cls._renderers.keys())


# Registrar renderizadores padrão
ContentRendererFactory.register_renderer("markdown", MarkdownRenderer())
ContentRendererFactory.register_renderer("plain", PlainTextRenderer())


def render_content(content: str, format_type: str = "markdown") -> str:
    """
    Função utilitária para renderizar conteúdo.

    Args:
        content: Conteúdo a ser renderizado
        format_type: Tipo do formato (padrão: markdown)

    Returns:
        HTML renderizado
    """
    try:
        renderer = ContentRendererFactory.get_renderer(format_type)
        return renderer.render(content)
    except ValueError as e:
        logger.warning(f"Formato não suportado, usando fallback: {e}")
        # Fallback para texto simples
        fallback_renderer = ContentRendererFactory.get_renderer("plain")
        return fallback_renderer.render(content)
