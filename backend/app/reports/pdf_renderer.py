"""
PDFRenderer – wraps WeasyPrint with a graceful HTML fallback
(LLD §3 reports folder – pdf_renderer.py).
"""
import os


class PDFRenderer:
    """Converts an HTML string to a PDF file on disk."""

    def render(self, html: str, output_dir: str, report_id: str) -> str:
        """
        Write HTML to disk and attempt WeasyPrint PDF conversion.

        Returns the path of the final file (PDF if successful, HTML otherwise).
        """
        os.makedirs(output_dir, exist_ok=True)
        html_path = os.path.join(output_dir, f"{report_id}.html")
        pdf_path = os.path.join(output_dir, f"{report_id}.pdf")

        # Always persist the HTML as a backup / fallback download
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(html)

        try:
            from weasyprint import HTML
            HTML(string=html, base_url=output_dir).write_pdf(pdf_path)
            return pdf_path
        except Exception:
            # WeasyPrint unavailable or failed – return HTML report
            return html_path
