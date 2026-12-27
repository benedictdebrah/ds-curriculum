"""Makes Plotly write charts as data, which the platform draws. Runs before each Python lesson.

Lessons use Plotly as usual. A chart's title doubles as its description for screen readers.
"""


def _write_charts_as_data():
    # Everything is imported here because lessons share this file's global names.
    import json
    from html import escape

    try:
        import plotly.io as pio
        from plotly.io.base_renderers import MimetypeRenderer
    except ImportError:
        return

    class DataRenderer(MimetypeRenderer):
        def to_mimebundle(self, fig_dict):
            layout = fig_dict.get("layout", {})
            title = layout.get("title") or {}
            text = title.get("text") if isinstance(title, dict) else title
            figure = {"data": fig_dict["data"], "layout": layout}
            # "</" could end the script element early.
            data = json.dumps(json.loads(pio.to_json(figure, validate=False))).replace("</", "<\\/")
            return {
                "text/html": f'<div data-plotly role="img" aria-label="{escape(text or "")}">'
                f'<script type="application/json">{data}</script></div>'
            }

    # Quarto selects one of these renderers by name.
    for name in ("notebook", "notebook_connected"):
        pio.renderers[name] = DataRenderer()


_write_charts_as_data()
del _write_charts_as_data
