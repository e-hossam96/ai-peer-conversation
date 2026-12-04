"""Brand theme for the Gradio interface.

Colours, type and shape come from the personal brand system (`../branding`):
paper/graphite grounds, ink text, a single Signal Orange accent, IBM Plex Sans
with JetBrains Mono for labels, 1px hairlines instead of shadows and 4px
corners. Every value here maps to a brand token; keep them in sync.
"""

import inspect
from pathlib import Path
from urllib.parse import quote

import gradio as gr

STATIC_DIR = Path(__file__).parent / "static"
FONTS_DIR = STATIC_DIR / "fonts"

AVATAR_AGENT_A = str(STATIC_DIR / "agent-a.svg")
AVATAR_AGENT_B = str(STATIC_DIR / "agent-b.svg")
FAVICON = str(STATIC_DIR / "favicon.svg")

# brand tokens: (light, dark)
PAPER = ("#F5F3EE", "#111214")
PAPER_RAISED = ("#FCFBF8", "#1A1B1E")
PAPER_SUNKEN = ("#EBE8E1", "#0B0C0D")
LINE = ("#D9D5CC", "#2E3034")
LINE_STRONG = ("#8A8C90", "#6B6E73")
INK = ("#15171A", "#EDEBE6")
INK_MUTED = ("#585B61", "#A2A39F")
SIGNAL = ("#B5380A", "#FF7442")
SIGNAL_HOVER = ("#9C3008", "#FF8A5E")
SIGNAL_SOFT = ("#F7E1D5", "#3A1F14")
ON_SIGNAL = ("#FFFFFF", "#111214")
DANGER = ("#A3221B", "#F07067")

# Gradio derives many defaults from hue scales, so give it brand-tuned ones.
signal_hue = gr.themes.Color(
    name="signal",
    c50="#FBF1EB",
    c100="#F7E1D5",
    c200="#EFC0A8",
    c300="#E2967A",
    c400="#FF7442",
    c500="#B5380A",
    c600="#B5380A",
    c700="#922D08",
    c800="#6E2206",
    c900="#4A1704",
    c950="#3A1F14",
)

warm_neutral = gr.themes.Color(
    name="warm-neutral",
    c50="#F5F3EE",
    c100="#EBE8E1",
    c200="#D9D5CC",
    c300="#C2BEB5",
    c400="#8A8C90",
    c500="#6B6E73",
    c600="#585B61",
    c700="#2E3034",
    c800="#1A1B1E",
    c900="#111214",
    c950="#0B0C0D",
)

SANS = ["IBM Plex Sans", "system-ui", "-apple-system", "Segoe UI", "sans-serif"]
MONO = ["JetBrains Mono", "ui-monospace", "SF Mono", "Menlo", "Consolas", "monospace"]


_THEME_VARIABLES = set(inspect.signature(gr.themes.Base.set).parameters)


def _pair(name: str, token: tuple[str, str]) -> dict[str, str]:
    """Theme variable for both modes: `name` (light) and, where Gradio has
    one, `name_dark`. Variables without a dark variant use the light value."""
    values = {name: token[0]}
    if f"{name}_dark" in _THEME_VARIABLES:
        values[f"{name}_dark"] = token[1]
    return values


def build_theme() -> gr.themes.Base:
    theme = gr.themes.Base(
        primary_hue=signal_hue,
        secondary_hue=warm_neutral,
        neutral_hue=warm_neutral,
        font=SANS,
        font_mono=MONO,
        radius_size=gr.themes.Size(
            xxs="2px", xs="2px", sm="2px", md="4px", lg="4px", xl="8px", xxl="8px"
        ),
        spacing_size=gr.themes.sizes.spacing_md,
        text_size=gr.themes.sizes.text_md,
    )

    variables: dict[str, str] = {}
    for name, token in {
        # grounds and text
        "body_background_fill": PAPER,
        "body_text_color": INK,
        "body_text_color_subdued": INK_MUTED,
        "background_fill_primary": PAPER_RAISED,
        "background_fill_secondary": PAPER_SUNKEN,
        "block_background_fill": PAPER_RAISED,
        "block_label_background_fill": PAPER_RAISED,
        "block_label_text_color": INK_MUTED,
        "block_title_text_color": INK,
        "block_info_text_color": INK_MUTED,
        "panel_background_fill": PAPER,
        # hairlines, not shadows
        "border_color_primary": LINE,
        "block_border_color": LINE,
        "panel_border_color": LINE,
        "border_color_accent": SIGNAL,
        "border_color_accent_subdued": LINE,
        # inputs carry meaning, so they get line-strong
        "input_background_fill": PAPER_RAISED,
        "input_background_fill_focus": PAPER_RAISED,
        "input_border_color": LINE_STRONG,
        "input_border_color_hover": INK_MUTED,
        "input_border_color_focus": SIGNAL,
        "input_placeholder_color": INK_MUTED,
        # the single accent
        "color_accent": SIGNAL,
        "color_accent_soft": PAPER_SUNKEN,
        "link_text_color": SIGNAL,
        "link_text_color_hover": SIGNAL,
        "link_text_color_visited": SIGNAL,
        "link_text_color_active": SIGNAL,
        "slider_color": SIGNAL,
        "loader_color": SIGNAL,
        "checkbox_background_color_selected": SIGNAL,
        "checkbox_border_color_selected": SIGNAL,
        # primary: signal fill, on-signal label
        "button_primary_background_fill": SIGNAL,
        "button_primary_background_fill_hover": SIGNAL_HOVER,
        "button_primary_text_color": ON_SIGNAL,
        "button_primary_text_color_hover": ON_SIGNAL,
        "button_primary_border_color": SIGNAL,
        "button_primary_border_color_hover": SIGNAL_HOVER,
        # secondary: line-strong outline on transparent
        "button_secondary_background_fill": ("transparent", "transparent"),
        "button_secondary_background_fill_hover": PAPER_SUNKEN,
        "button_secondary_text_color": INK,
        "button_secondary_text_color_hover": INK,
        "button_secondary_border_color": LINE_STRONG,
        "button_secondary_border_color_hover": INK_MUTED,
        # stop: outline in danger, used only for halting a run
        "button_cancel_background_fill": ("transparent", "transparent"),
        "button_cancel_background_fill_hover": PAPER_SUNKEN,
        "button_cancel_text_color": DANGER,
        "button_cancel_text_color_hover": DANGER,
        "button_cancel_border_color": DANGER,
        "button_cancel_border_color_hover": DANGER,
        "error_text_color": DANGER,
        "error_border_color": DANGER,
        "error_background_fill": PAPER_RAISED,
    }.items():
        variables.update(_pair(name, token))

    return theme.set(
        **variables,
        # everything is flat; hover darkens the border instead of lifting
        shadow_drop="none",
        shadow_drop_lg="none",
        shadow_inset="none",
        shadow_spread="0px",
        shadow_spread_dark="0px",
        block_shadow="none",
        block_shadow_dark="none",
        button_primary_shadow="none",
        button_primary_shadow_hover="none",
        button_secondary_shadow="none",
        button_secondary_shadow_hover="none",
        input_shadow="none",
        input_shadow_focus="none",
        input_shadow_dark="none",
        input_shadow_focus_dark="none",
        button_border_width="1px",
        block_border_width="1px",
        input_border_width="1px",
        button_large_text_weight="500",
        button_small_text_weight="500",
        block_title_text_weight="500",
        block_label_text_weight="500",
        section_header_text_weight="500",
        prose_header_text_weight="600",
    )


def _font_face(family: str, file: str, weight: int) -> str:
    url = f"/gradio_api/file={quote((FONTS_DIR / file).as_posix())}"
    return (
        "@font-face {"
        f' font-family: "{family}"; src: url("{url}") format("woff2");'
        f" font-weight: {weight}; font-style: normal; font-display: swap; }}"
    )


FONT_FACES = "\n".join(
    [
        _font_face("IBM Plex Sans", "ibm-plex-sans-latin-400-normal.woff2", 400),
        _font_face("IBM Plex Sans", "ibm-plex-sans-latin-500-normal.woff2", 500),
        _font_face("IBM Plex Sans", "ibm-plex-sans-latin-600-normal.woff2", 600),
        _font_face("JetBrains Mono", "jetbrains-mono-latin-400-normal.woff2", 400),
        _font_face("JetBrains Mono", "jetbrains-mono-latin-500-normal.woff2", 500),
    ]
)

CSS = (
    FONT_FACES
    + """
:root {
    --hm-ink: #15171A; --hm-ink-muted: #585B61; --hm-line: #D9D5CC;
    --hm-line-strong: #8A8C90; --hm-signal: #B5380A; --hm-paper-sunken: #EBE8E1;
}
.dark {
    --hm-ink: #EDEBE6; --hm-ink-muted: #A2A39F; --hm-line: #2E3034;
    --hm-line-strong: #6B6E73; --hm-signal: #FF7442; --hm-paper-sunken: #0B0C0D;
    --color-accent: #FF7442; /* Gradio has no dark variant for this one */
}

.gradio-container { max-width: 1120px !important; margin: 0 auto !important; }

/* site bar: lockup left, nav and theme toggle right */
.hm-site-header {
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    padding: 24px 0; border-bottom: 1px solid var(--hm-line);
}
.hm-lockup {
    display: inline-flex; align-items: center; gap: 10px;
    color: var(--hm-ink) !important; text-decoration: none !important;
}
.hm-lockup svg { height: 22px; width: auto; display: block; }
.hm-lockup span {
    font: 600 18px/24px "IBM Plex Sans", system-ui, sans-serif; letter-spacing: -0.01em;
}
.hm-mark .hm-h { fill: var(--hm-ink); }
.hm-mark .hm-dot { fill: var(--hm-signal); }
.hm-nav { display: flex; align-items: center; gap: 24px; font-size: 15px; }
.hm-nav a { color: var(--hm-ink-muted) !important; text-decoration: none !important; }
.hm-nav a:hover { color: var(--hm-ink) !important; }
.hm-theme-toggle {
    font: 500 14px/20px "IBM Plex Sans", system-ui, sans-serif; color: var(--hm-ink);
    background: transparent; border: 1px solid var(--hm-line-strong); border-radius: 4px;
    padding: 6px 12px; cursor: pointer; transition: background-color .15s ease;
}
.hm-theme-toggle:hover { background: var(--hm-paper-sunken); }
.hm-theme-toggle:focus-visible { outline: 2px solid var(--hm-signal); outline-offset: 2px; }

/* hero */
.hm-header { padding: 64px 0 32px; }
.hm-label {
    font: 500 12px/16px "JetBrains Mono", ui-monospace, monospace;
    letter-spacing: 0.08em; text-transform: uppercase; color: var(--hm-ink-muted);
}
.hm-header h1 {
    font: 600 44px/52px "IBM Plex Sans", system-ui, sans-serif;
    letter-spacing: -0.02em; color: var(--hm-ink); margin: 12px 0 16px;
}
.hm-header h1 .hm-signal { color: var(--hm-signal); }
.hm-header p {
    font: 400 20px/32px "IBM Plex Sans", system-ui, sans-serif;
    color: var(--hm-ink-muted); max-width: 68ch; margin: 0;
}
@media (max-width: 860px) {
    .hm-nav .hm-nav-link { display: none; }
    .hm-header { padding: 48px 0 24px; }
}
@media (max-width: 640px) {
    .hm-header h1 { font-size: 32px; line-height: 40px; }
    .hm-header p { font-size: 17px; line-height: 28px; }
}

/* section headings above each input */
.hm-section { margin: 8px 0 4px; }
.hm-section h3 {
    font: 600 20px/28px "IBM Plex Sans", system-ui, sans-serif;
    color: var(--hm-ink); margin: 4px 0 0;
}

/* tabs: mono labels, signal underline on the selected one */
.tab-wrapper button, .tab-nav button {
    font-family: "JetBrains Mono", ui-monospace, monospace !important;
    text-transform: uppercase; letter-spacing: 0.08em; font-size: 12px !important;
}

/* chat: square-ish avatars with a hairline, no bubble shadows */
.conversation-box .avatar-container,
.conversation-box .avatar-container img { border-radius: 4px !important; }
.conversation-box .avatar-container { border: 1px solid var(--hm-line); }
.conversation-box .message, .conversation-box .bubble { box-shadow: none !important; }

/* status line reads as data */
.hm-status, .hm-status p {
    font: 400 14px/22px "JetBrains Mono", ui-monospace, monospace !important;
    color: var(--hm-ink-muted) !important;
}

/* footer: site link, token row, tagline */
.hm-footer {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 16px; margin-top: 96px; padding: 24px 0 32px; border-top: 1px solid var(--hm-line);
}
.hm-footer a {
    font: 400 14px/22px "JetBrains Mono", ui-monospace, monospace;
    color: var(--hm-ink-muted) !important; text-decoration: none !important;
}
.hm-footer a:hover { color: var(--hm-ink) !important; }
.hm-token-row { display: flex; gap: 4px; }
.hm-token-row span { width: 10px; height: 10px; background: var(--hm-line); }
.hm-token-row span.on { background: var(--hm-signal); }
footer { display: none !important; } /* Gradio's own footer */
"""
)

# The "h." mark, recoloured through CSS so it follows light and dark mode.
_MARK_SVG = (
    '<svg class="hm-mark" viewBox="0 0 70 64" aria-hidden="true">'
    '<rect class="hm-h" x="8" y="6" width="12" height="52"/>'
    '<rect class="hm-h" x="8" y="26" width="36" height="12"/>'
    '<rect class="hm-h" x="32" y="26" width="12" height="32"/>'
    '<rect class="hm-dot" x="50" y="46" width="12" height="12"/>'
    "</svg>"
)

SPACE_URL = "https://huggingface.co/spaces/e-hossam96/ai-peer-conversation"
SITE_URL = "https://hossammostafa.ai"

HEADER_HTML = f"""<div class="hm-site-header">
    <a class="hm-lockup" href="{SITE_URL}" aria-label="Hossam Mostafa, home">
        {_MARK_SVG}<span>Hossam Mostafa</span>
    </a>
    <nav class="hm-nav" aria-label="Main">
        <a class="hm-nav-link" href="{SPACE_URL}/tree/main" target="_blank"
           rel="noopener">Source code</a>
        <a class="hm-nav-link" href="{SITE_URL}" target="_blank"
           rel="noopener">More work</a>
        <button class="hm-theme-toggle" id="hm-theme-toggle" type="button">Dark theme</button>
    </nav>
</div>
<header class="hm-header">
    <span class="hm-label">LLM agents · Dialogue demo</span>
    <h1>AI peer <span class="hm-signal">conversation</span></h1>
    <p>Give two language models their own personas and one question to
    discuss. Watch the exchange stream in, stop it at any turn, rewrite the
    last message and let them continue from there.</p>
</header>"""

FOOTER_HTML = f"""<div class="hm-footer">
    <a href="{SITE_URL}">hossammostafa.ai</a>
    <div class="hm-token-row" aria-hidden="true">
        <span></span><span></span><span></span><span class="on"></span><span></span><span></span>
    </div>
    <span class="hm-label">AI engineering, measured.</span>
</div>"""

# Runs once the app has mounted. Gradio marks dark mode with a `dark` class
# on <body>; the toggle flips it and remembers the choice. gr.HTML does not
# run scripts, so the click is handled by delegation from the document.
THEME_JS = """
() => {
    const KEY = "hm-theme";
    const apply = (theme) => {
        document.body.classList.toggle("dark", theme === "dark");
        const btn = document.getElementById("hm-theme-toggle");
        if (btn) btn.textContent = theme === "dark" ? "Light theme" : "Dark theme";
    };
    const current = () => document.body.classList.contains("dark") ? "dark" : "light";
    const saved = localStorage.getItem(KEY);
    apply(saved || current());
    document.addEventListener("click", (e) => {
        if (!e.target.closest("#hm-theme-toggle")) return;
        const next = current() === "dark" ? "light" : "dark";
        localStorage.setItem(KEY, next);
        apply(next);
    });
}
"""


def section(label: str, title: str) -> str:
    """Mono eyebrow label above a sentence-case heading."""
    return (
        f'<div class="hm-section"><span class="hm-label">{label}</span>'
        f"<h3>{title}</h3></div>"
    )


THUMBNAIL_URL = f"{SPACE_URL}/resolve/main/static/thumbnail.png"
_DESCRIPTION = "Two language models discuss one question, turn by turn."

# Link-preview tags, so a shared Space URL shows static/thumbnail.png.
HEAD_HTML = f"""
<meta property="og:title" content="AI peer conversation">
<meta property="og:description" content="{_DESCRIPTION}">
<meta property="og:image" content="{THUMBNAIL_URL}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{THUMBNAIL_URL}">
<meta name="description" content="{_DESCRIPTION}">
"""
