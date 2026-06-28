import re
from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class PrivacyReportGenerator:
    """
    Generates professional PDF privacy analysis reports.
    Includes emoji stripping to prevent PDF crashes.
    """

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._register_fonts()
        self._setup_custom_styles()

    def _register_fonts(self):
        """Registers modern fonts for a cleaner PDF look."""
        try:
            pdfmetrics.registerFont(TTFont("Roboto", "Roboto-Regular.ttf"))
            pdfmetrics.registerFont(TTFont("Roboto-Bold", "Roboto-Bold.ttf"))
            self.base_font = "Roboto"
            self.bold_font = "Roboto-Bold"
        except:
            # fallback
            self.base_font = "Helvetica"
            self.bold_font = "Helvetica-Bold"

    def _clean_text(self, text):
        if not isinstance(text, str):
            return str(text)
        return re.sub(r"[^\x00-\x7F]+", "", text).strip()

    def _setup_custom_styles(self):
        """Sets up heading, body, bullet, and table styles."""

        # Title
        self.styles.add(
            ParagraphStyle(
                name="TitleLarge",
                fontName=self.bold_font,
                fontSize=28,
                leading=32,
                alignment=1,
                spaceAfter=20,
            )
        )

        # Section header
        self.styles.add(
            ParagraphStyle(
                name="SectionHeader",
                fontName=self.bold_font,
                fontSize=18,
                leading=22,
                textColor=colors.darkblue,
                spaceBefore=20,
                spaceAfter=10,
            )
        )

        # Subheader
        self.styles.add(
            ParagraphStyle(
                name="SubHeader",
                fontName=self.bold_font,
                fontSize=14,
                leading=18,
                textColor=colors.black,
                spaceBefore=10,
                spaceAfter=6,
            )
        )

        # Custom body text (avoid conflict with default "BodyText")
        self.styles.add(
            ParagraphStyle(
                name="BodyTextCustom",
                fontName=self.base_font,
                fontSize=11,
                leading=14,
                spaceAfter=8,
            )
        )

        # Bullet list
        self.styles.add(
            ParagraphStyle(
                name="BulletCustom",
                fontName=self.base_font,
                fontSize=11,
                leading=14,
                leftIndent=15,
                bulletIndent=8,
            )
        )

    def _build_category_scores_table(self, category_scores):
        data = [["Category", "Score", "Severity", "Reasoning"]]

        for category, info in category_scores.items():
            data.append(
                [
                    Paragraph(self._clean_text(category)),
                    Paragraph(str(info.get("score", ""))),
                    Paragraph(str(info.get("severity", ""))),
                    Paragraph(self._clean_text(info.get("reasoning", ""))),
                ]
            )

        table = Table(data, colWidths=[120, 40, 60, 260])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), self.bold_font),
                    ("FONTSIZE", (0, 0), (-1, 0), 12),
                    ("ALIGN", (1, 1), (1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.black),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )

        return table

    def generate_comprehensive_report(
        self, company, analysis, explanation, recommendations, comparison=None
    ):
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            rightMargin=0.75 * inch,
        )

        story = []
        # Title
        story.append(
            Paragraph(
                f"{self._clean_text(company)} Privacy Analysis Report",
                self.styles["TitleLarge"],
            )
        )
        story.append(
            Paragraph(
                f"Generated: {datetime.now().strftime('%Y-%m-%d')}",
                self.styles["BodyTextCustom"],
            )
        )
        story.append(Spacer(1, 0.3 * inch))

        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles["SectionHeader"]))
        story.append(
            Paragraph(
                explanation.get("overall_explanation", ""),
                self.styles["BodyTextCustom"],
            )
        )
        story.append(
            Paragraph(
                f"<b>Overall Score: {analysis["score_result"].get('overall_score', 0)}/100</b>",
                self.styles["BodyTextCustom"],
            )
        )
        story.append(
            Paragraph(
                analysis["score_result"].get("summary", ""),
                self.styles["BodyTextCustom"],
            )
        )

        # Key Findings
        story.append(Paragraph("Key Findings", self.styles["SectionHeader"]))
        for f in explanation.get("key_findings", []):
            story.append(
                Paragraph(
                    f"<b>{self._clean_text(f.get('point', ''))}</b>: "
                    f"{self._clean_text(f.get('score', ''))}",
                    self.styles["BodyTextCustom"],
                )
            )

        # Implications
        story.append(Paragraph("Implications", self.styles["SectionHeader"]))
        story.append(
            Paragraph(
                explanation.get("implications", ""), self.styles["BodyTextCustom"]
            )
        )

        # Category Scores Table
        story.append(
            Paragraph("Detailed Category Scores", self.styles["SectionHeader"])
        )
        story.append(
            self._build_category_scores_table(
                analysis["score_result"].get("category_scores", {})
            )
        )
        story.append(Spacer(1, 0.3 * inch))

        # User Recommendations
        story.append(Paragraph("User Recommendations", self.styles["SectionHeader"]))
        for item in recommendations.get("user_recommendations", {}).get(
            "immediate_actions", []
        ):
            story.append(
                Paragraph(
                    f"• <b>{self._clean_text(item.get('action', ''))}</b>: "
                    f"{self._clean_text(item.get('how_to', ''))}",
                    self.styles["BulletCustom"],
                )
            )

        # Stakeholder Recommendations
        story.append(
            Paragraph("Stakeholder Recommendations", self.styles["SectionHeader"])
        )
        for fix in recommendations.get("stakeholder_recommendations", {}).get(
            "critical_fixes", []
        ):
            story.append(
                Paragraph(
                    f"<b>Issue:</b> {self._clean_text(fix.get('current_issue', ''))}",
                    self.styles["BodyTextCustom"],
                )
            )
            story.append(
                Paragraph(
                    f"<b>Fix:</b> {self._clean_text(fix.get('fix', ''))}",
                    self.styles["BodyTextCustom"],
                )
            )

        doc.build(story)
        buffer.seek(0)
        return buffer
