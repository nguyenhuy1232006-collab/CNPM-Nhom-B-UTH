"""Safe server-side Markdown rendering for knowledge article versions."""

from markdown_it import MarkdownIt
import nh3


_MARKDOWN = MarkdownIt(
    "commonmark",
    {
        "html": False,
        "breaks": False,
        "linkify": False,
        "typographer": False,
    },
).enable("table")

_ALLOWED_TAGS = {
    "p", "br",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li",
    "table", "thead", "tbody", "tr", "th", "td",
    "pre", "code",
    "blockquote",
    "em", "strong", "del",
    "hr",
    "a",
}

_ALLOWED_ATTRIBUTES = {
    "a": {"href", "title"},
}


def render_markdown(source):
    """Convert Markdown to sanitized HTML.

    Raw HTML is disabled in the Markdown parser.
    Images are deliberately excluded until internal attachment
    authorization is implemented.
    """
    if not source:
        return ""

    rendered = _MARKDOWN.render(source)

    return nh3.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        url_schemes={"http", "https", "mailto"},
        link_rel="noopener noreferrer",
        strip_comments=True,
    )
