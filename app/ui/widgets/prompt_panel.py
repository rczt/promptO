from __future__ import annotations

from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.domain.models import TemplateId
from app.domain.templates import ALL_TEMPLATES


class PromptPanel(QWidget):
    """Right-side panel displaying prompt and analysis tools."""

    templateChanged = pyqtSignal(str)
    reformatLocalRequested = pyqtSignal()
    reformatOllamaRequested = pyqtSignal()
    copyEditedRequested = pyqtSignal()
    resetEditedRequested = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()

        self._path_label = QLabel("No image selected")
        self._preview = QLabel()
        self._preview.setFixedHeight(220)
        self._preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview.setStyleSheet("background: #EEE; border: 1px solid #CCC;")

        # editors
        self.raw_edit = QPlainTextEdit()
        self.edited_edit = QPlainTextEdit()

        # template controls
        self.template_combo = QComboBox()
        self.template_combo.addItem(ALL_TEMPLATES["BASIC"].title, "BASIC")
        self.template_combo.addItem(ALL_TEMPLATES["ADVANCED"].title, "ADVANCED")

        self.local_btn = QPushButton("Reformater (local)")
        self.ollama_btn = QPushButton("Reformater (Ollama)")

        # ollama controls
        self.model_edit = QLineEdit("gemma3n")
        self.instruction_edit = QPlainTextEdit()
        self.instruction_edit.setPlainText(
            "Reformat the SOURCE PROMPT into the TARGET TEMPLATE.\n"
            "Keep original meaning, do not invent details.\n"
            "Fill what you can; leave unknown fields blank.\n"
            "Output ONLY the filled template."
        )

        self.copy_btn = QPushButton("Copier EDITED")
        self.reset_btn = QPushButton("Reset EDITED = RAW")

        self._build_ui()
        self._connect()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        root.addWidget(self._path_label)
        root.addWidget(self._preview)

        tabs = QTabWidget()

        # Prompt tab
        prompt_tab = QWidget()
        pl = QVBoxLayout(prompt_tab)
        pl.addWidget(QLabel("Prompt RAW (extrait)"))
        pl.addWidget(self.raw_edit, 1)
        pl.addWidget(QLabel("Prompt EDITED (modifiable)"))
        pl.addWidget(self.edited_edit, 1)

        btn_row = QHBoxLayout()
        btn_row.addWidget(self.copy_btn)
        btn_row.addWidget(self.reset_btn)
        btn_row.addStretch(1)
        pl.addLayout(btn_row)

        # Templates tab
        tpl_tab = QWidget()
        tl = QVBoxLayout(tpl_tab)

        tpl_box = QGroupBox("Template")
        fl = QFormLayout(tpl_box)
        fl.addRow("Choix:", self.template_combo)
        tl.addWidget(tpl_box)

        tl.addWidget(self.local_btn)
        tl.addWidget(self.ollama_btn)
        tl.addStretch(1)

        # Ollama tab
        oll_tab = QWidget()
        ol = QVBoxLayout(oll_tab)
        cfg = QGroupBox("Ollama")
        cfgl = QFormLayout(cfg)
        cfgl.addRow("Model:", self.model_edit)
        ol.addWidget(cfg)
        ol.addWidget(QLabel("Instruction"))
        ol.addWidget(self.instruction_edit, 1)
        ol.addStretch(1)

        tabs.addTab(prompt_tab, "Prompt")
        tabs.addTab(tpl_tab, "Templates")
        tabs.addTab(oll_tab, "Ollama")

        root.addWidget(tabs, 1)

    def _connect(self) -> None:
        self.template_combo.currentIndexChanged.connect(self._emit_template)
        self.local_btn.clicked.connect(self.reformatLocalRequested)
        self.ollama_btn.clicked.connect(self.reformatOllamaRequested)
        self.copy_btn.clicked.connect(self.copyEditedRequested)
        self.reset_btn.clicked.connect(self.resetEditedRequested)

    def _emit_template(self) -> None:
        tpl_id = str(self.template_combo.currentData())
        self.templateChanged.emit(tpl_id)

    def set_image(self, path: Optional[Path]) -> None:
        """Update the header (path + preview)."""
        if path is None:
            self._path_label.setText("No image selected")
            self._preview.setPixmap(QPixmap())
            return

        self._path_label.setText(str(path))
        img = QImage(str(path))
        if not img.isNull():
            pix = QPixmap.fromImage(img).scaledToHeight(220, Qt.TransformationMode.SmoothTransformation)
            self._preview.setPixmap(pix)

    def set_template(self, template_id: TemplateId) -> None:
        """Set combo box selection."""
        idx = self.template_combo.findData(template_id)
        if idx >= 0:
            self.template_combo.setCurrentIndex(idx)

    def get_selected_template(self) -> TemplateId:
        return str(self.template_combo.currentData())  # type: ignore[return-value]

    def get_ollama_model(self) -> str:
        return self.model_edit.text().strip()

    def get_ollama_instruction(self) -> str:
        return self.instruction_edit.toPlainText().strip()
