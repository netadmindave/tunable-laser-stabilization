"""Help → Manual (the docs, rendered) and Help → About (version, patch, build)."""
from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QTabWidget, QTextBrowser, QVBoxLayout

from .. import _build

MANUAL = (("User guide", "user-guide.md"), ("Troubleshooting", "troubleshooting.md"),
          ("Installation", "installation.md"), ("Configuration", "configuration.md"))


def docs_dir() -> Path:
    """docs/ beside the source (installed app) or inside the exe."""
    for d in (Path(getattr(sys, "_MEIPASS", "")) / "docs", Path(__file__).resolve().parents[2] / "docs"):
        if d.is_dir():
            return d
    return Path("docs")


class ManualDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manual — Tunable Laser Stabilization")
        self.resize(1000, 760)
        v = QVBoxLayout(self)
        tabs = QTabWidget()
        d = docs_dir()
        for title, fn in MANUAL:
            p = d / fn
            if not p.exists():
                continue
            tb = QTextBrowser()
            tb.setOpenExternalLinks(True)
            tb.setMarkdown(p.read_text(encoding="utf-8"))
            tabs.addTab(tb, title)
        if tabs.count() == 0:
            tb = QTextBrowser()
            tb.setPlainText(f"The manual files weren't found (looked in {d}).")
            tabs.addTab(tb, "Manual")
        v.addWidget(tabs)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)


def about_text() -> str:
    i = _build.info()
    from PySide6 import __version__ as pyside
    rows = [("Version", i["version"]), ("Patch", str(i["patch"])),
            ("Built", i["built"] or ("—" if not i["frozen"] else "unknown")),
            ("Git commit", i["git"] or "—"),
            ("Running", "portable exe" if i["frozen"] else "from source (installed app)"),
            ("Python", platform.python_version()), ("Qt / PySide6", pyside), ("Windows", platform.platform())]
    body = "".join(f"<tr><td style='color:#9AA4B2;padding-right:16px'>{k}</td><td>{v}</td></tr>" for k, v in rows)
    return (f"<h3>Tunable Laser Stabilization</h3><p>HP 8168D laser locked to the GPS-locked comb: SLICE-OPL #2 "
            f"→ Brimrose AOM, beat measured on the HP 8563E.</p><table>{body}</table>"
            f"<p style='color:#9AA4B2'>BSD-3-Clause · Copyright (c) 2026, Dave Smith</p>")


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About")
        v = QVBoxLayout(self)
        lbl = QLabel(about_text())
        lbl.setTextFormat(lbl.textFormat().RichText)
        lbl.setTextInteractionFlags(lbl.textInteractionFlags() | lbl.textInteractionFlags().TextSelectableByMouse)
        v.addWidget(lbl)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
