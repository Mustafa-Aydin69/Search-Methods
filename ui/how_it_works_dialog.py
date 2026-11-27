"""'Nasıl çalışır?' window: the problem, how to use the app, the algorithms, colors and timing."""

from __future__ import annotations

import html

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap, QTextDocument
from PySide6.QtWidgets import QDialog, QHBoxLayout, QPushButton, QTextBrowser, QVBoxLayout, QWidget

from core.search import SearchAlgorithm
from ui import theme

# Whether each algorithm is guaranteed to return the cheapest path on this problem.
_CHEAPEST = {
    "UCS": "Garanti",
    "IDS": "Hayır, en az adımlı yolu bulur",
    "BDS": "Evet (iki yönlü maliyet araması)",
    "A*": "Garanti (sezgisel tutarlı)",
    "SMA*": "Bellek yeterse",
    "RBFS": "Garanti",
}


# fill, outline, outline width, label. Drawn like the map's nodes.
SWATCHES = (
    (theme.ROUTE, theme.INK, 1.5, "Seçilen düğüm"),
    (theme.EXAMINED, theme.INK, 1.5, "Bu adımda incelenen ardıl"),
    (theme.CARD, theme.FRONTIER, 3.0, "Fringe'te bekleyen düğüm (mavi halka)"),
    (theme.INK, theme.INK, 1.5, "Daha önce genişletilmiş düğüm"),
    (theme.CARD, theme.DANGER, 2.5, "Hedef ({goal}), kesik kırmızı halka"),
    (theme.CARD, theme.INK, 2.5, "Başlangıç ({start}), çift halka"),
)


def _swatch(fill: str, outline: str, width: float) -> QPixmap:
    # QTextBrowser cannot draw CSS borders, so swatches are small images.
    pixmap = QPixmap(36, 36)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(outline), width * 2))
    painter.setBrush(QColor(fill))
    painter.drawEllipse(5, 5, 26, 26)
    painter.end()
    return pixmap


def _section(title: str) -> str:
    return (f"<h3 style='font-family:{theme.MONO_FONT}; font-size:11px; letter-spacing:1px; "
            f"color:{theme.FRONTIER}; margin:18px 0 6px'>{title.upper()}</h3>")


def build_html(algorithms: list[SearchAlgorithm], start: str, goal: str) -> str:
    rows = []
    for a in algorithms:
        how, _, fringe = a.description.partition(" · Fringe: ")
        rows.append(
            f"<tr><td style='padding:6px 10px 6px 0; font-family:{theme.DISPLAY_FONT}; font-size:18px; "
            f"font-weight:700'>{html.escape(a.name)}</td>"
            f"<td style='padding:6px 10px'>{html.escape(how)}</td>"
            f"<td style='padding:6px 10px; color:{theme.INK_SOFT}'>{html.escape(fringe)}</td>"
            f"<td style='padding:6px 0 6px 10px'>{_CHEAPEST.get(a.name, '')}</td></tr>"
        )
    header = "".join(
        f"<th style='text-align:left; padding:0 10px 6px 0; color:{theme.INK_SOFT}; "
        f"font-family:{theme.MONO_FONT}; font-size:10px'>{t}</th>"
        for t in ("ALGORİTMA", "NASIL SEÇER", "FRINGE'TE NE GÖRÜRSÜN", "EN UCUZ YOL")
    )
    steps = [
        ("Algoritmayı seç.", "Sağ üstteki menüden altı algoritmadan birini seç."),
        ("Adım adım ilerle.", "‹ ve › ile tek tek ilerle ya da Otomatik oynat'a bas; hızı kaydırıcıyla ayarla."),
        ("Fringe panelini izle.", "Her adımda bekleyen düğümler, seçimde kullanılan değerlerle sırasıyla listelenir."),
        ("Sonucu oku.", "Son adımda bulunan yol, toplam maliyet ve çalışma süresi gösterilir. Yol yoksa 'Çözüm yok' yazar."),
        ("Karşılaştır.", "'Tümünü çalıştır ve karşılaştır' BDS hariç beş algoritmanın sonucunu tek tabloda açar."),
    ]
    step_rows = "".join(
        f"<tr><td style='padding:4px 12px 4px 0; font-family:{theme.DISPLAY_FONT}; font-size:22px; "
        f"font-weight:700; color:{theme.ROUTE}'>{i}</td><td><b>{t}</b> {d}</td></tr>"
        for i, (t, d) in enumerate(steps, 1)
    )
    color_rows = "".join(
        f"<tr><td style='padding:3px 10px 3px 0'><img src='swatch:{i}' width='18' height='18'></td>"
        f"<td>{text.format(start=start, goal=goal)}</td></tr>"
        for i, (_, _, _, text) in enumerate(SWATCHES)
    )

    return f"""
    <div style='font-family:"{theme.BODY_FONT}"; font-size:13px; color:{theme.INK}'>
    {_section("Problem")}
    <p>Romanya'daki 20 şehir ve aralarındaki yollar bir graf olarak verilir. Kenarlardaki sayılar
    kilometre cinsinden yol maliyetidir. Amaç {start}'tan {goal}'e gitmek. Sezgisel değer <b>h(n)</b>,
    bir şehirden {goal}'e kuş uçuşu mesafedir; A*, SMA* ve RBFS aynı h(n)'i kullanır.</p>
    {_section("Kullanım")}
    <table>{step_rows}</table>
    {_section("Algoritmalar")}
    <table cellspacing='0'><tr>{header}</tr>{''.join(rows)}</table>
    {_section("Haritadaki renkler")}
    <table>{color_rows}</table>
    {_section("Süre nasıl ölçülür?")}
    <p style='background:{theme.PAPER_DEEP}; padding:10px'>Algoritma önce animasyon olmadan çalıştırılır ve süresi
    o anda ölçülür. Tek arama yaklaşık 0,1 ms sürdüğü için arama binlerce kez tekrarlanır ve en kararlı
    ortalama gösterilir. Bu sırada her adım kaydedilir; ekranda izlediğin şey bu kaydın tekrarıdır.
    Bu yüzden animasyon beklemeleri ve senin adımlar arasında geçirdiğin süre ölçüme girmez.</p>
    </div>
    """


class HowItWorksDialog(QDialog):
    def __init__(self, algorithms: list[SearchAlgorithm], start: str, goal: str,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Nasıl çalışır?")
        self.resize(880, 720)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        self.browser = QTextBrowser()
        self.browser.setStyleSheet(f"background: {theme.CARD}; border: 1px solid {theme.PAPER_DEEP}; "
                                   f"border-radius: 10px; padding: 12px;")
        doc = self.browser.document()
        for i, (fill, outline, width, _) in enumerate(SWATCHES):
            doc.addResource(QTextDocument.ResourceType.ImageResource, QUrl(f"swatch:{i}"),
                            _swatch(fill, outline, width))
        self.browser.setHtml(build_html(algorithms, start, goal))
        layout.addWidget(self.browser, 1)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        close = QPushButton("Kapat")
        close.clicked.connect(self.accept)
        buttons.addWidget(close)
        layout.addLayout(buttons)
