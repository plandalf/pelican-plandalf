"""Standalone literal tags for Pelican articles and pages."""

import re
import shlex
from copy import copy
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit

from pelican.contents import Article, Page

from pelican.plugins import signals

MODES = ("live", "test")
OPTIONS = {
    "buy": {
        "label": None,
        "mode": MODES,
        "frame": ("modal", "slideout", "bottom", "fullscreen"),
        "size": ("standard", "compact", "wide", "fullscreen"),
        "timer": None,
        "align": ("left", "center", "right"),
        "css": None,
    },
    "checkout": {"mode": MODES},
    "timer": {"frame": ("inline", "bar", "banner")},
}
SLUG = re.compile(r"[a-zA-Z0-9_-]+")
HOST = re.compile(
    r"([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev", re.IGNORECASE | re.ASCII
)
# Markdown emits code, Docutils may wrap individual words in spans.
TAG = re.compile(
    r"<p>\s*<(code|tt)\b[^>]*>((?:<span[^>]*>)?plandalf-(?:(?!</?(?:code|tt|p)\b).)*)</\1>\s*</p>",
    re.DOTALL,
)
STYLE = "float:none;width:auto;background:#12645d;color:white;padding:.7em 1.3em;border:0;border-radius:8px;font:inherit;cursor:pointer"


def settings(config):
    host = config.get("PLANDALF_HOST", "admin.plandalf.dev")
    mode = config.get("PLANDALF_MODE", "live")
    every = config.get("PLANDALF_LOAD_ON_EVERY_PAGE", False)
    if not isinstance(host, str) or len(host) > 253 or not HOST.fullmatch(host):
        raise ValueError("pelicanconf.py: invalid PLANDALF_HOST")
    if mode not in MODES or not isinstance(every, bool):
        raise ValueError(
            "pelicanconf.py: use live or test and a boolean for PLANDALF_LOAD_ON_EVERY_PAGE"
        )
    return host.lower(), mode, every


def render(tag, mode):
    name, *args = shlex.split(tag)
    kind = name.removeprefix("plandalf-")
    if kind not in OPTIONS or not args:
        raise ValueError(
            "expected plandalf-buy, plandalf-checkout or plandalf-timer and a link or slug"
        )
    slug = args.pop(0)
    if kind != "timer" and re.fullmatch(
        r"https?://[^/\s?#]+/[^\s]*", slug, re.IGNORECASE
    ):
        link = urlsplit(slug)
        if not link.hostname or "\\" in slug:
            raise ValueError("invalid Checkout link")
        slug = link.path.rstrip("/").split("/")[-1]
    values = {}
    for arg in args:
        key, _, value = arg.partition("=")
        if key in values or key not in OPTIONS[kind] or not value.strip():
            raise ValueError(f"invalid or repeated option {key}")
        choices = OPTIONS[kind][key]
        if choices and value not in choices:
            raise ValueError(f"choose {key} from {choices}")
        values[key] = value
    if not SLUG.fullmatch(slug) or not SLUG.fullmatch(values.get("timer", "ok")):
        raise ValueError("invalid Checkout link or Timer slug")
    mode = values.get("mode", mode)
    if kind == "timer":
        return f'<div data-plandalf-promo="{slug}" data-plandalf-frame="{values.get("frame", "inline")}"></div>'
    if kind == "checkout":
        return f'<div data-plandalf-mount="{slug}" data-plandalf-mode="{mode}" style="margin:1em 0; isolation: isolate; width: 100%"></div>'
    extra = "".join(
        f' data-plandalf-{attr}="{values[key]}"'
        for key, attr in (("size", "size"), ("timer", "apply-promo"))
        if key in values
    )
    return (
        f'<div style="margin:1em 0; text-align:{values.get("align", "left")}">'
        f'<button type="button" class="{escape(values.get("css", "plandalf-button"))}" style="{STYLE}" '
        f'data-plandalf-present="{slug}" data-plandalf-mode="{mode}" '
        f'data-plandalf-frame="{values.get("frame", "modal")}"{extra}>{escape(values.get("label", "Buy now"))}</button></div>'
    )


def prepare(item):
    if not isinstance(item, (Article, Page)) or not TAG.search(item._content or ""):
        return

    def replace(match):
        text = unescape(re.sub(r"</?span[^>]*>", "", match[2]))
        try:
            return render(text, settings(item.settings)[1])
        except ValueError as error:
            raise SystemExit(f"{item.source_path}: {error}") from error

    # Summarize plain prose before Pelican truncates the HTML.
    prose = copy(item)
    prose._content = TAG.sub("", item._content)
    item._summary = item.metadata["summary"] = TAG.sub("", prose.summary)
    item._content = TAG.sub(replace, item._content)


def clean_feed(sender, feed):
    for entry in feed.items:
        for field in ("description", "content"):
            if entry.get(field):
                entry[field] = re.sub(
                    r'<div style="margin:1em 0; text-align:\w+"><button [^>]*data-plandalf-present="[^"]+"[^>]*>[^<]*</button></div>|<div data-plandalf-(?:mount|promo)="[^"]+"[^>]*></div>',
                    "",
                    entry[field],
                )


def inject(path, context):
    path = Path(path)
    if path.suffix.lower() not in (".html", ".htm"):
        return
    host, _, every = settings(context)
    html = path.read_text(encoding="utf8")
    src = f"https://{host}/js/plandalf-sdk.js"
    if not every and not re.search(
        r'<(?:button|div) [^>]*data-plandalf-(present|mount|promo)="', html
    ):
        return
    if src in html:
        return
    script = f'<script async src="{src}"></script>'
    end = html.lower().rfind("</body>")
    path.write_text(
        html + script if end < 0 else html[:end] + script + html[end:], encoding="utf8"
    )


def register():
    signals.content_object_init.connect(prepare)
    signals.feed_generated.connect(clean_feed)
    signals.content_written.connect(inject)
