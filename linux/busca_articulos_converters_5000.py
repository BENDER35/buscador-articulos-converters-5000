#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Buscador de Artículos de Segunda Mano Cash Converters 5000
==========================================================

Busca artículos en https://www.cashconverters.es, muestra su ficha y permite
la compra directa o búsqueda en otras tiendas de segunda mano.

El programa usa únicamente la biblioteca estándar de Python 3.10 o superior.
No necesita instalación de dependencias externas.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import html as _html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import webbrowser
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Sequence
from xml.sax.saxutils import escape as _xml_escape

APP_NAME = "Buscador de Artículos Cash Converters 5000"
APP_VERSION = "1.1.0"
BASE_URL = "https://www.cashconverters.es"
CATALOG_URL = BASE_URL + "/catalogos"
USER_AGENT = (
    "BuscadorArticulosCashConverters5000/1.0 "
    "(+https://github.com/BENDER35/buscador-articulos-converters-5000)"
)
CACHE_TTL_SECONDS = 6 * 60 * 60
DEFAULT_LIMIT = 20

# ---------------------------------------------------------------------------
# Modelo de datos
# ---------------------------------------------------------------------------


@dataclass
class Item:
    """Ficha de un artículo de segunda mano."""

    slug: str
    title: str
    category: str = ""
    code: str = ""
    price: str = ""
    condition: str = ""
    buy_url: str = ""
    detail_url: str = ""

    @property
    def authors_text(self) -> str:
        return self.category


# ---------------------------------------------------------------------------
# Descarga y análisis de la web
# ---------------------------------------------------------------------------


def _http_get(url: str, timeout: int = 35, retries: int = 3) -> str:
    """Descarga una URL con reintentos y cabeceras de navegador."""
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
                "Accept-Language": "es-ES,es;q=0.9,en;q=0.7",
                "Cache-Control": "no-cache",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="replace")
        except Exception as exc:  # noqa: BLE001 - se reintenta cualquier fallo de red
            last_error = exc
            if attempt < retries:
                time.sleep(0.8 * attempt)
    raise RuntimeError(f"No se pudo descargar {url}: {last_error}") from last_error


def _cache_path() -> Path:
    root = os.environ.get("XDG_CACHE_HOME")
    if root:
        base = Path(root)
    elif os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        base = Path.home() / ".cache"
    return base / "buscador-articulos-converters-5000" / "catalogo.json"


def _rsc_payload(html_text: str) -> str:
    """Extrae y une los fragmentos RSC que Next.js incrusta en la página."""
    calls = re.findall(
        r"self\.__next_f\.push\((\[.*?\])\)</script>", html_text, flags=re.S
    )
    parts: list[str] = []
    for raw in calls:
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(value, list) and len(value) >= 2 and isinstance(value[1], str):
            parts.append(value[1])
    return "".join(parts)


def parse_catalog_html(html_text: str) -> list[Item]:
    """Obtiene la lista de artículos del catálogo de Cash Converters."""
    rsc = _rsc_payload(html_text)
    marker = '"items":['
    pos = rsc.find(marker)
    if pos < 0:
        raise RuntimeError(
            "La página del catálogo no contiene la lista de artículos esperada. "
            "Puede que Cash Converters haya cambiado su web."
        )
    start = pos + len(marker) - 1  # apunta al '['
    depth = 0
    in_string = False
    escaped = False
    end = -1
    for index in range(start, len(rsc)):
        char = rsc[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    end = index + 1
                    break
    if end < 0:
        raise RuntimeError("No se pudo delimitar la lista de artículos del catálogo.")
    raw_items = json.loads(rsc[start:end])
    items: list[Item] = []
    for item in raw_items:
        if not isinstance(item, dict) or not item.get("slug"):
            continue
        items.append(
            Item(
                slug=str(item.get("slug", "")),
                title=str(item.get("title", "")).strip() or "(Sin título)",
                category=str(item.get("category", "") or ""),
                code=str(item.get("code", "") or ""),
                price=str(item.get("price", "") or ""),
                condition=str(item.get("condition", "") or ""),
            )
        )
    if not items:
        raise RuntimeError("El catálogo se descargó, pero no se encontró ningún artículo.")
    return items


def _clean_html(fragment: str) -> str:
    """Convierte un fragmento HTML en texto plano legible."""
    if not fragment:
        return ""
    fragment = re.sub(r"<!--.*?-->", "", fragment, flags=re.S)
    fragment = re.sub(r"(?i)<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"(?i)</p\s*>", "\n\n", fragment)
    fragment = re.sub(r"(?i)</div\s*>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment, flags=re.S)
    fragment = _html.unescape(fragment)
    fragment = fragment.replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in fragment.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _first(pattern: str, text: str, default: str = "") -> str:
    match = re.search(pattern, text, flags=re.S | re.I)
    return match.group(1) if match else default


def parse_detail_html(html_text: str, item: Item) -> Item:
    """Completa una ficha con los datos de su página de detalle."""
    enriched = Item(**asdict(item))
    enriched.detail_url = item.web_link
    enriched.title = _clean_html(
        _first(r'<h1[^>]*class="[^"]*detail-title[^"]*"[^>]*>(.*?)</h1>', html_text)
    ) or enriched.title

    # Price
    price_text = _clean_html(
        _first(r'<span[^>]*class="[^"]*detail-price[^"]*"[^>]*>(.*?)</span>', html_text)
    )
    if price_text:
        enriched.price = price_text

    # Condition
    condition = _clean_html(
        _first(r'<span[^>]*class="[^"]*detail-condition[^"]*"[^>]*>(.*?)</span>', html_text)
    )
    if condition:
        enriched.condition = condition

    # Buy URL
    buy_match = re.search(
        r'<a[^>]*class="[^"]*detail-buy[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
        html_text,
        flags=re.S | re.I,
    )
    if buy_match:
        enriched.buy_url = _html.unescape(buy_match.group(1)).strip()

    return enriched


def load_catalog(force_refresh: bool = False, cache_file: Path | None = None) -> list[Item]:
    """Carga el catálogo, usando una caché local de 6 horas cuando es posible."""
    cache = cache_file or _cache_path()
    if not force_refresh and cache.exists():
        try:
            payload = json.loads(cache.read_text(encoding="utf-8"))
            fetched = float(payload.get("fetched_at", 0))
            if time.time() - fetched < CACHE_TTL_SECONDS:
                items = [Item(**itm) for itm in payload.get("items", [])]
                if items:
                    return items
        except (OSError, ValueError, TypeError):
            pass

    try:
        html_text = _http_get(CATALOG_URL)
        items = parse_catalog_html(html_text)
    except Exception:
        if cache.exists():
            try:
                payload = json.loads(cache.read_text(encoding="utf-8"))
                items = [Item(**itm) for itm in payload.get("items", [])]
                if items:
                    print(
                        "Aviso: no se pudo actualizar el catálogo; se usa la copia local.",
                        file=sys.stderr,
                    )
                    return items
            except (OSError, ValueError, TypeError):
                pass
        raise

    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(
            json.dumps(
                {"fetched_at": time.time(), "items": [asdict(i) for i in items]},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
    except OSError:
        pass
    return items


def fetch_detail(item: Item) -> Item:
    """Descarga y analiza la ficha individual del artículo."""
    return parse_detail_html(_http_get(item.web_link), item)


# ---------------------------------------------------------------------------
# Búsqueda
# ---------------------------------------------------------------------------


def normalize(text: object) -> str:
    """Minúsculas, sin acentos y con espacios normalizados."""
    value = unicodedata.normalize("NFKD", str(text or ""))
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.casefold()
    return re.sub(r"\s+", " ", value).strip()


import unicodedata


def search_items(items: Sequence[Item], query: str, limit: int = DEFAULT_LIMIT) -> list[Item]:
    """Busca por título, categoría, código, precio o condición."""
    query_norm = normalize(query)
    if not query_norm:
        return list(items[:limit])
    tokens = query_norm.split()

    scored: list[tuple[int, str, Item]] = []
    for item in items:
        fields = [
            normalize(item.title),
            normalize(item.category),
            normalize(item.code),
            normalize(item.price),
            normalize(item.condition),
            normalize(item.slug.replace("-", " ")),
        ]
        haystack = " | ".join(fields)
        if not all(token in haystack for token in tokens):
            continue
        score = 0
        title = fields[0]
        if title == query_norm:
            score += 200
        if title.startswith(query_norm):
            score += 100
        if query_norm in title:
            score += 60
        for token in tokens:
            if token in title:
                score += 12
            if token in fields[1]:  # category
                score += 6
        scored.append((score, title, item))

    scored.sort(key=lambda item: (-item[0], item[1], item[2].slug))
    return [item[2] for item in scored[: max(1, limit)]]


# ---------------------------------------------------------------------------
# Documentos: datos comunes
# ---------------------------------------------------------------------------


def _generated_at() -> str:
    return _dt.datetime.now().astimezone().strftime("%d/%m/%Y %H:%M")


def item_sections(item: Item) -> list[tuple[str, str]]:
    """Secciones (tipo, texto) que comparten los tres formatos."""
    rows: list[tuple[str, str]] = [
        ("title", APP_NAME),
        ("subtitle", "Ficha informativa del artículo"),
        ("meta", f"Generado el {_generated_at()} desde {BASE_URL}"),
        ("h1", item.title),
        ("category", f"Categoría: {item.category or 'No especificada'}"),
        ("code", f"Código: {item.code or 'No asignado'}"),
        ("price", f"Precio: {item.price or 'Consultar'}"),
        ("condition", f"Estado: {item.condition or 'No especificado'}"),
    ]
    rows.append(("h2", "Datos del artículo"))
    rows.append(("body", f"Enlace de detalle: {item.web_link}"))
    rows.append(("h2", "Comprar el artículo"))
    if item.buy_url:
        rows.append(("body", "Enlace de compra directa:"))
        rows.append(("link", item.buy_url))
    else:
        rows.append(("body", "La web no ha facilitado un enlace de compra para este título."))
    rows.append(("body", f"Página del artículo en Cash Converters: {item.detail_url}"))
    rows.append(("h2", "Fuente y aviso"))
    rows.append(
        (
            "small",
            "Información obtenida del catálogo público de www.cashconverters.es. "
            "Este documento es una ficha informativa y no reproduce el contenido "
            "del artículo. Los precios y la disponibilidad pueden cambiar; confirma "
            "los datos en la página de compra.",
        )
    )
    rows.append(("small", f"Generado por {APP_NAME} v{APP_VERSION} · Licencia MIT."))
    return rows


def safe_filename(title: str, max_length: int = 80) -> str:
    value = unicodedata.normalize("NFKD", title)
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = re.sub(r"[^A-Za-z0-9._ -]+", "", value)
    value = re.sub(r"\s+", "_", value).strip("._- ")
    return (value or "articulo")[:max_length]


# ---------------------------------------------------------------------------
# PDF (generador mínimo, sin dependencias)
# ---------------------------------------------------------------------------


def _pdf_escape(text: str) -> bytes:
    raw = text.encode("cp1252", errors="replace")
    return raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def _wrap(text: str, width_chars: int) -> list[str]:
    text = str(text or "").replace("\t", "    ")
    result: list[str] = []
    for paragraph in text.splitlines() or [""]:
        if not paragraph.strip():
            result.append("")
            continue
        result.extend(
            textwrap.wrap(
                paragraph,
                width=max(12, width_chars),
                break_long_words=True,
                break_on_hyphens=False,
                replace_whitespace=True,
            )
            or [""]
        )
    return result


import textwrap


def _pdf_pages(rows: Sequence[tuple[str, str]]) -> list[list[tuple[int, float, str, int, str]]]:
    pages: list[list[tuple[int, float, str, int, str]]] = []
    current: list[tuple[int, float, str, int, str]] = []
    y = 790.0
    left = 52

    def new_page() -> None:
        nonlocal current, y
        if current:
            pages.append(current)
        current = []
        y = 790.0

    for kind, text in rows:
        if kind in ("title", "subtitle", "meta", "h1", "author", "quote", "h2"):
            size = {
                "title": 20,
                "subtitle": 12,
                "meta": 9,
                "h1": 17,
                "author": 11,
                "quote": 11,
                "h2": 13,
            }[kind]
        else:
            size = 10 if kind == "small" else 11
        font = "F2" if kind in ("title", "h1", "h2", "author") else "F1"
        indent = 0
        width = 495
        if kind == "quote":
            indent = 16
            width = 470
        elif kind == "kv":
            indent = 8
            width = 480
        gap_after = {"title": 6, "subtitle": 2, "meta": 14, "h1": 4, "author": 10,
                     "quote": 12, "h2": 6, "kv": 2, "body": 8, "small": 3,
                     "link": 3}.get(kind, 4)
        for line in _wrap(text, int(width / (size * 0.49))):
            if y < 62:
                new_page()
            current.append((left + indent, y, font, size, line))
            y -= size * 1.38
        y -= gap_after
    if current:
        pages.append(current)
    return pages


def write_pdf(item: Item, path: Path) -> Path:
    pages = _pdf_pages(item_sections(item))
    page_count = len(pages)
    font_regular = 3 + 2 * page_count
    font_bold = font_regular + 1
    objects: dict[int, bytes] = {}
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    kids = " ".join(f"{3 + 2 * index} 0 R" for index in range(page_count))
    objects[2] = f"<< /Type /Pages /Kids [{kids}] /Count {page_count} >>".encode()
    for index, lines in enumerate(pages):
        page_id = 3 + 2 * index
        content_id = page_id + 1
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_regular} 0 R /F2 {font_bold} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode()
        stream = bytearray()
        for x, y, font, size, line in lines:
            stream += b"BT /" + font.encode() + b" " + str(size).encode()
            stream += b" Tf 1 0 0 1 " + str(round(x, 2)).encode() + b" "
            stream += str(round(y, 2)).encode() + b" Tm ("
            stream += _pdf_escape(line) + b") Tj ET\n"
        objects[content_id] = (
            f"<< /Length {len(stream)} >>\nstream\n".encode()
            + bytes(stream)
            + b"\nendstream"
        )
    objects[font_regular] = (
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
        b"/Encoding /WinAnsiEncoding >>"
    )
    objects[font_bold] = (
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
        b"/Encoding /WinAnsiEncoding >>"
    )
    objects[1] = (
        b"<< /Type /Catalog /Pages 2 0 R /Lang (es-ES) "
        b"/ViewerPreferences << /DisplayDocTitle true >> >>"
    )
    max_id = max(objects)
    buffer = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0] * (max_id + 1)
    for object_id in range(1, max_id + 1):
        offsets[object_id] = len(buffer)
        buffer += f"{object_id} 0 obj\n".encode() + objects[object_id] + b"\nendobj\n"
    xref_pos = len(buffer)
    buffer += f"xref\n0 {max_id + 1}\n".encode()
    buffer += b"0000000000 65535 f \n"
    for object_id in range(1, max_id + 1):
        buffer += f"{offsets[object_id]:010d} 00000 n \n".encode()
    buffer += (
        f"trailer\n<< /Size {max_id + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    ).encode()
    path.write_bytes(bytes(buffer))
    return path


# ---------------------------------------------------------------------------
# DOCX (OOXML mínimo, sin dependencias)
# ---------------------------------------------------------------------------


def _xml(text: object) -> str:
    return _xml_escape(str(text or ""), {'"': "&quot;"})


def _docx_runs(text: str, *, bold: bool = False, color: str | None = None,
               size: int | None = None) -> str:
    properties = []
    if bold:
        properties.append("<w:b/>")
    if color:
        properties.append(f'<w:color w:val="{color}"/>')
    if size:
        properties.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr = f"<w:rPr>{''.join(properties)}</w:rPr>" if properties else ""
    lines = str(text or "").split("\n")
    runs = []
    for index, line in enumerate(lines):
        if index:
            runs.append("<w:br/>")
        runs.append(
            f'<w:r>{rpr}<w:t xml:space="preserve">{_xml(line)}</w:t></w:r>'
        )
    return "".join(runs)


def write_docx(item: Item, path: Path) -> Path:
    rows = item_sections(item)
    paragraphs: list[str] = []
    for kind, text in rows:
        if kind == "title":
            paragraphs.append(
                '<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr>'
                + _docx_runs(text, bold=True, size=40, color="1F4E79")
                + "</w:p>"
            )
        elif kind == "subtitle":
            paragraphs.append(
                '<w:p><w:pPr><w:pStyle w:val="Subtitle"/></w:pPr>'
                + _docx_runs(text, size=26, color="555555")
                + "</w:p>"
            )
        elif kind == "meta":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="240"/></w:pPr>'
                + _docx_runs(text, size=18, color="666666")
                + "</w:p>"
            )
        elif kind == "h1":
            paragraphs.append(
                '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
                + _docx_runs(text, bold=True, size=32, color="1F4E79")
                + "</w:p>"
            )
        elif kind == "h2":
            paragraphs.append(
                '<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr>'
                + _docx_runs(text, bold=True, size=26, color="2E75B6")
                + "</w:p>"
            )
        elif kind == "category":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                + _docx_runs(text, size=20)
                + "</w:p>"
            )
        elif kind == "code":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                + _docx_runs(text, size=18, color="555555")
                + "</w:p>"
            )
        elif kind == "price":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                + _docx_runs(text, bold=True, size=21, color="C00000")
                + "</w:p>"
            )
        elif kind == "condition":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                + _docx_runs(text, size=20)
                + "</w:p>"
            )
        elif kind == "link" and buy_url:
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>'
                + _docx_runs(text, bold=True, size=22, color="0563C1")
                + "</w:hyperlink></w:p>"
            )
        elif kind == "small":
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                + _docx_runs(text, size=17, color="666666")
                + "</w:p>"
            )
        else:
            paragraphs.append(
                '<w:p><w:pPr><w:spacing w:after="160"/></w:pPr>'
                + _docx_runs(text, size=21)
                + "</w:p>"
            )

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<w:body>"
        + "".join(paragraphs)
        + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" '
        'w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
        "</w:body></w:document>"
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:docDefaults><w:rPrDefault><w:rPr>"
        '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>'
        '<w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="es-ES"/>'
        "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>"
        '<w:spacing w:after="120" w:line="276" w:lineRule="auto"/>'
        "</w:pPr></w:pPrDefault></w:docDefaults>"
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
        '<w:name w:val="Normal"/><w:qFormat/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/>'
        '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:spacing w:after="120"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/>'
        '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
        '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:keepNext/><w:spacing w:before="360" w:after="160"/>'
        '<w:outlineLvl w:val="0"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>'
        '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/>'
        '<w:outlineLvl w:val="1"/></w:pPr></w:style>'
        "</w:styles>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdStyles" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    if item.buy_url:
        rels_xml += (
            '<Relationship Id="rIdBuy" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
            f'Target="{_xml(item.buy_url)}" TargetMode="External"/>'
        )
    rels_xml += "</Relationships>"
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/metadata/core-properties" '
        'Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" '
        'Target="docProps/app.xml"/>'
        "</Relationships>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        '<Override PartName="/docProps/core.xml" '
        'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        "</Types>"
    )
    now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties '
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:dcmitype="http://purl.org/dc/dcmitype/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f"<dc:title>{_xml(item.title)}</dc:title>"
        f"<dc:creator>{_xml(APP_NAME)}</dc:creator>"
        f'<cp:lastModifiedBy>{_xml(APP_NAME)}</cp:lastModifiedBy>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
        "</cp:coreProperties>"
    )
    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
        'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
        f"<Application>{_xml(APP_NAME)}</Application>"
        "<DocSecurity>0</DocSecurity><ScaleCrop>false</ScaleCrop>"
        f"<Company>{_xml(APP_NAME)}</Company>"
        "<LinksUpToDate>false</LinksUpToDate><SharedDoc>false</SharedDoc>"
        "<HyperlinksChanged>false</HyperlinksChanged><AppVersion>1.0</AppVersion>"
        "</Properties>"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", root_rels)
        archive.writestr("word/document.xml", document_xml)
        archive.writestr("word/styles.xml", styles_xml)
        archive.writestr("word/_rels/document.xml.rels", rels_xml)
        archive.writestr("docProps/core.xml", core_xml)
        archive.writestr("docProps/app.xml", app_xml)
    return path


# ---------------------------------------------------------------------------
# ODT (OpenDocument Text mínimo, sin dependencias)
# ---------------------------------------------------------------------------


def _odt_text(text: str) -> str:
    escaped = _xml(text)
    return escaped.replace("\n", "<text:line-break/>")


def write_odt(item: Item, path: Path) -> Path:
    rows = item_sections(item)
    buy_url = item.buy_url
    body: list[str] = []
    for kind, text in rows:
        if kind == "title":
            body.append(
                '<text:h text:style-name="Title" text:outline-level="1">'
                f"{_odt_text(text)}</text:h>"
            )
        elif kind == "subtitle":
            body.append(f'<text:p text:style-name="Subtitle">{_odt_text(text)}</text:p>')
        elif kind == "meta":
            body.append(f'<text:p text:style-name="Meta">{_odt_text(text)}</text:p>')
        elif kind == "h1":
            body.append(
                '<text:h text:style-name="Heading_20_1" text:outline-level="1">'
                f"{_odt_text(text)}</text:h>"
            )
        elif kind == "h2":
            body.append(
                '<text:h text:style-name="Heading_20_2" text:outline-level="2">'
                f"{_odt_text(text)}</text:h>"
            )
        elif kind == "category":
            body.append(f'<text:p text:style-name="Data">{_odt_text(text)}</text:p>')
        elif kind == "code":
            body.append(f'<text:p text:style-name="Data">{_odt_text(text)}</text:p>')
        elif kind == "price":
            body.append(f'<text:p text:style-name="Data" color="#C00000"><b>{_odt_text(text)}</b></text:p>')
        elif kind == "condition":
            body.append(f'<text:p text:style-name="Data">{_odt_text(text)}</text:p>')
        elif kind == "link" and buy_url:
            body.append(
                '<text:p text:style-name="Link"><text:a xlink:type="simple" '
                f'xlink:href="{_xml(buy_url)}">{_odt_text(text)}</text:a></text:p>'
            )
        elif kind == "small":
            body.append(f'<text:p text:style-name="Small">{_odt_text(text)}</text:p>')
        else:
            body.append(f'<text:p text:style-name="Body">{_odt_text(text)}</text:p>')

    content_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
        'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
        'xmlns:xlink="http://www.w3.org/1999/xlink" '
        'office:version="1.2">'
        "<office:automatic-styles>"
        '<style:style style:name="Title" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.2in/>'
        '<style:text-properties fo:font-size="20pt" fo:font-weight="bold" fo:color="#1F4E79"/>'
        "</style:style>"
        '<style:style style:name="Subtitle" style:family="paragraph">'
        '<style:text-properties fo:font-size="12pt" fo:color="#555555"/>'
        "</style:style>"
        '<style:style style:name="Meta" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.3in/>'
        '<style:text-properties fo:font-size="9pt" fo:color="#666666"/>'
        "</style:style>"
        '<style:style style:name="Data" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.03in/>'
        '<style:text-properties fo:font-size="11pt"/>'
        "</style:style>"
        '<style:style style:name="Body" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.1in/>'
        '<style:text-properties fo:font-size="11pt"/>'
        "</style:style>"
        '<style:style style:name="Small" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.05in/>'
        '<style:text-properties fo:font-size="8.5pt" fo:color="#666666"/>'
        "</style:style>"
        "</office:automatic-styles>"
        "<office:body><office:text>"
        + "".join(body)
        + "</office:text></office:body></office:document-content>"
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-styles '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
        'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
        'office:version="1.2">'
        "<office:styles>"
        '<style:style style:name="Standard" style:family="paragraph">'
        '<style:paragraph-properties fo:margin-bottom="0.1in/>'
        '<style:text-properties fo:font-size="11pt" fo:font-family="Liberation Serif"/>'
        "</style:style>"
        '<style:style style:name="Heading" style:family="paragraph" '
        'style:parent-style-name="Standard">'
        '<style:paragraph-properties fo:keep-with-next="always"/>'
        '<style:text-properties fo:font-weight="bold"/>'
        "</style:style>"
        "</office:styles>"
        "<office:automatic-styles/>"
        "<office:master-styles>"
        '<style:master-page style:name="Standard" style:page-layout-name="Mpm1"/>'
        "</office:master-styles>"
        "</office:document-styles>"
    )
    meta_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-meta '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'office:version="1.2"><office:meta>'
        f"<dc:title>{_xml(item.title)}</dc:title>"
        f"<dc:creator>{_xml(APP_NAME)}</dc:creator>"
        f"<meta:generator>{_xml(APP_NAME)} {APP_VERSION}</meta:generator>"
        f"<dc:description>Ficha informativa generada desde {BASE_URL}</dc:description>"
        "</office:meta></office:document-meta>"
    )
    settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-settings '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:config="urn:oasis:names:tc:opendocument:xmlns:config:1.0" '
        'office:version="1.2"><office:settings>'
        '<config:config-item-set config:name="ooo:view-settings">'
        '<config:config-item config:name="ViewAreaTop" config:type="long">0</config:config-item>'
        '<config:config-item config:name="ViewAreaLeft" config:type="long">0</config:config-item>'
        '<config:config-item config:name="ViewAreaWidth" config:type="long">20000</config:config-item>'
        '<config:config-item config:name="ViewAreaHeight" config:type="long">20000</config:config-item>'
        "</config:config-item-set></office:settings></office:document-settings>"
    )
    manifest_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<manifest:manifest '
        'xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" '
        'manifest:version="1.2">'
        '<manifest:file-entry manifest:full-path="/" '
        'manifest:version="1.2" manifest:media-type="application/vnd.oasis.opendocument.text"/>'
        '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
        '<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>'
        '<manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/>'
        '<manifest:file-entry manifest:full-path="settings.xml" manifest:media-type="text/xml"/>'
        "</manifest:manifest>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        info = zipfile.ZipInfo("mimetype", date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_STORED
        archive.writestr(info, "application/vnd.oasis.opendocument.text")
        for name, data in (
            ("content.xml", content_xml),
            ("styles.xml", styles_xml),
            ("meta.xml", meta_xml),
            ("settings.xml", settings_xml),
            ("META-INF/manifest.xml", manifest_xml),
        ):
            archive.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
    return path


# ---------------------------------------------------------------------------
# Guardado y presentación
# ---------------------------------------------------------------------------


def save_item(item: Item, fmt: str, output_dir: Path) -> list[Path]:
    fmt = fmt.casefold()
    formats = ["pdf", "docx", "odt"] if fmt == "all" else [fmt]
    valid = {"pdf", "docx", "odt", "all"}
    if fmt not in valid:
        raise ValueError(f"Formato no válido: {fmt}. Usa pdf, docx, odt o all.")
    output_dir.mkdir(parents=True, exist_ok=True)
    base = safe_filename(item.title)
    paths: list[Path] = []
    for extension in formats:
        path = output_dir / f"{base}.{extension}"
        if extension == "pdf":
            write_pdf(item, path)
        elif extension == "docx":
            write_docx(item, path)
        else:
            write_odt(item, path)
        paths.append(path)
    return paths


def print_item(item: Item, number: int | None = None) -> None:
    prefix = f"[{number}] " if number is not None else ""
    print(f"{prefix}{item.title}")
    print(f"    {item.category or ''}")
    extra = []
    if item.code:
        extra.append("Código " + item.code)
    if item.price:
        extra.append(item.price)
    if item.condition:
        extra.append(f"Estado: {item.condition}")
    if extra:
        print("    " + " · ".join(extra))


def print_detail(item: Item) -> None:
    print()
    print("=" * 72)
    print(item.title)
    print("=" * 72)
    print(f"Categoría: {item.category or 'No especificada'}")
    print(f"Código: {item.code or 'No asignado'}")
    print(f"Precio: {item.price or 'Consultar en la web'}")
    print(f"Estado: {item.condition or 'No especificado'}")
    print(f"\nWeb: {item.detail_url}")
    if item.buy_url:
        print(f"Comprar: {item.buy_url}")


# ---------------------------------------------------------------------------
# Librerías online / Tiendas
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Store:
    """Buscador público de una tienda de segunda mano."""

    key: str
    name: str
    template: str
    manual: bool = False


STORES: tuple[Store, ...] = (
    Store("cex", "CEX", "https://www.cex.es/buscar/{query}"),
    Store("cash_converters", "Cash Converters", "https://www.cashconverters.es/buscar/{query}"),
    Store(
        "agapea",
        "Agapea",
        "https://www.agapea.com/buscar/buscador.php?texto={query}",
    ),
    Store(
        "casadellibro",
        "Casa del Libro",
        "https://www.casadellibro.com/?query={query}",
        manual=True,
    ),
    Store(
        "iberlibro",
        "Iberlibro",
        "https://www.iberlibro.com/servlet/SearchResults?kn={query}&sts=t",
    ),
    Store(
        "amazon",
        "Amazon.es",
        "https://www.amazon.es/s?k={query}",
        manual=True,
    ),
    Store(
        "fnac",
        "FNAC",
        "https://www.fnac.es/search/?query={query}",
        manual=True,
    ),
    Store(
        "elcorteingles",
        "El Corte Inglés",
        "https://www.elcorteingles.es/libros/buscar/?q={query}",
        manual=True,
    ),
    Store(
        "google",
        "Google Shopping",
        "https://www.google.com/search?tbm=shop&q={query}",
    ),
)


@dataclass
class StoreLink:
    """Enlace de búsqueda de un artículo dentro de una tienda."""

    store: Store
    url: str


@dataclass
class StoreResult:
    """Resultado de comprobar una tienda."""

    link: StoreLink
    status: str
    detail: str = ""

    @property
    def label(self) -> str:
        return {
            "found": "✓ Encontrado",
            "not_found": "· Sin resultados",
            "manual": "? Comprobar en la web",
            "link": "→ Solo enlace",
            "error": "! No se pudo comprobar",
        }.get(self.status, self.status)


def isdigit_digits(value: str) -> str:
    """Devuelve el código sin guiones, espacios ni otros separadores."""
    return re.sub(r"[^0-9]", "", value or "").upper()


def store_query(item: Item) -> str:
    """Término de búsqueda: el código si existe; si no, título y categoría."""
    code = isdigit_digits(item.code)
    if code:
        return code
    query_parts = [item.title or ""]
    if item.category:
        query_parts.append(item.category)
    return " ".join(part for part in query_parts if part).strip()


def store_links(item: Item) -> list[StoreLink]:
    """Enlaces de búsqueda del artículo en cada tienda."""
    query = urllib.parse.quote_plus(store_query(item))
    links: list[StoreLink] = []
    for store in STORES:
        url = store.template.format(query=query)
        if url:
            links.append(StoreLink(store, url))
    return links


def _store_fetch(url: str, timeout: float = 12.0) -> tuple[int, str]:
    """Descarga una página sin reintentos y conserva el código HTTP."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "es-ES,es;q=0.9,en;q=0.7",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.status, response.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(str(exc)) from exc


def _visible_text(html_text: str) -> str:
    """Texto visible de una página, sin etiquetas ni scripts."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html_text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", __import__('html').unescape(text)).strip()


def _title_matches(item_title: str, page_text: str) -> bool:
    """Comprueba si el título aparece en el texto de la página."""
    title = normalize(item_title)
    page = normalize(page_text)
    if not title or len(title) < 4:
        return False
    if title in page:
        return True
    if len(title) >= 12:
        probe = title[: max(12, min(40, len(title)))]
        return probe in page
    return False


def check_store(
    item: Item,
    link: StoreLink,
    timeout: float = 12.0,
    fetch=None,
) -> StoreResult:
    """Comprueba si la tienda muestra el artículo en su buscador."""
    fetcher = fetch or _store_fetch
    try:
        status, page = fetcher(link.url, timeout)
    except Exception as exc:  # noqa: BLE001
        state = "manual" if link.store.manual else "error"
        return StoreResult(link, state, str(exc))
    if status >= 400:
        state = "manual" if link.store.manual else "error"
        return StoreResult(link, state, f"HTTP {status}")
    if _title_matches(item.title, _visible_text(page)):
        return StoreResult(link, "found", "título localizado en la búsqueda")
    if link.store.manual:
        return StoreResult(link, "manual", "requiere abrir la web")
    return StoreResult(link, "not_found", "sin resultados visibles")


def check_stores(
    item: Item,
    timeout: float = 12.0,
    workers: int = 6,
    fetch=None,
    verify: bool = True,
) -> list[StoreResult]:
    """Comprueba todas las tiendas en paralelo, conservando el orden."""
    links = store_links(item)
    if not verify:
        return [
            StoreResult(link, "found" if link.store.key in ("cex", "cash_converters") else "link", "sin comprobar")
            if link.store.key in ("cex", "cash_converters")
            else StoreResult(link, "link", "sin comprobar")
            for link in links
        ]
    fetcher = fetch or _store_fetch
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(check_store, item, link): link for link in links}
        results: list[StoreResult] = []
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
        # Ordenar resultados para mantener el orden original de STORES
        result_map = {r.link.store.key: r for r in results}
        return [result_map[key] for key in STORES if key in result_map]


# ---------------------------------------------------------------------------
# Ejecución principal
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="busca_articulos_converters_5000.py",
        description="Busca artículos de segunda mano en Cash Converters y otras tiendas",
    )
    parser.add_argument("-q", "--query", required=True, help="Palabra, título o código")
    parser.add_argument("-f", "--format", default="list", help="Formato: list, pdf, docx, odt o all")
    parser.add_argument("-s", "--select", type=int, default=1, help="Número de resultado (1, 2, 3...)")
    parser.add_argument("-o", "--output", default="documentos", help="Carpeta de salida")
    parser.add_argument("--stores", action="store_true", help="Busca el artículo en otras tiendas")
    parser.add_argument("--buy", action="store_true", help="Abrir enlace de compra")
    parser.add_argument("--selftest", action="store_true", help="Comprueba documentos y conexión")
    parser.add_argument("--version", action="store_true", help="Muestra la versión")
    parser.add_argument("-h", "--help", action="store_true", help="Muestra la ayuda")

    args = parser.parse_args()

    if args.version:
        print(f"{APP_VERSION}")
        return

    if args.help:
        parser.print_help()
        return

    # Cargar catálogo
    try:
        items = load_catalog()
    except Exception as e:
        print(f"Error cargando catálogo: {e}", file=sys.stderr)
        sys.exit(1)

    # Buscar artículos
    resultados = search_items(items, args.query, DEFAULT_LIMIT)

    if not resultados:
        print(f"Ningún artículo encontrado con la query: {args.query}")
        sys.exit(0)

    if args.format == "list":
        for i, item in enumerate(resultados, 1):
            print_item(item, i)
        if len(resultados) > 0 and args.select and args.select <= len(resultados):
            selected = resultados[args.select - 1]
            print_detail(selected)
            if args.buy and selected.buy_url:
                webbrowser.open(selected.buy_url)
        elif args.stores:
            for item in resultados[:3]:
                links = store_links(item)
                for link in links:
                    print(f"{link.store.name}: {link.url}")
        return

    # Formato de documento
    if args.select and 1 <= args.select <= len(resultados):
        selected = resultados[args.select - 1]
    else:
        selected = resultados[0]

    output_dir = Path(args.output)
    try:
        paths = save_item(selected, args.format, output_dir)
        print(f"Ficha guardada en: {', '.join(str(p) for p in paths)}")
        if args.buy and selected.buy_url:
            webbrowser.open(selected.buy_url)
    except Exception as e:
        print(f"Error guardando ficha: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()