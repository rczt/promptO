from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

from PyQt6.QtCore import QObject, QRunnable, Qt, QThreadPool, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QMessageBox

from app.domain.models import ImageItem, TemplateId
from app.services.prompt_analyzer import PromptAnalyzer
from app.services.prompt_extractor import PromptExtractor


class LlmSignals(QObject):
    """Signals for LLM background work."""
    done = pyqtSignal(str)
    error = pyqtSignal(str)


class LlmTask(QRunnable):
    """Background task for Ollama calls."""

    def __init__(self, analyzer: PromptAnalyzer, prompt: str, template_id: TemplateId, model: str, instruction: str, signals: LlmSignals) -> None:
        super().__init__()
        self._analyzer = analyzer
        self._prompt = prompt
        self._template_id = template_id
        self._model = model
        self._instruction = instruction
        self._signals = signals

    def run(self) -> None:
        try:
            out = self._analyzer.reformat_with_ollama(
                prompt=self._prompt,
                template_id=self._template_id,
                model=self._model,
                instruction=self._instruction,
            )
            self._signals.done.emit(out)
        except Exception as e:
            self._signals.error.emit(str(e))


@dataclass(slots=True)
class Selection:
    path: Path
    item: ImageItem


class AppController(QObject):
    """Main application controller (signals/slots glue)."""

    selectionChanged = pyqtSignal(object)  # Path|None

    def __init__(self, panel, parent=None) -> None:  # noqa: ANN001
        super().__init__(parent)
        self._panel = panel
        self._extractor = PromptExtractor()
        self._analyzer = PromptAnalyzer()
        self._pool = QThreadPool.globalInstance()

        self._items: Dict[Path, ImageItem] = {}
        self._current: Optional[Selection] = None

        self._panel.templateChanged.connect(self.on_template_changed)
        self._panel.reformatLocalRequested.connect(self.on_reformat_local)
        self._panel.reformatOllamaRequested.connect(self.on_reformat_ollama)
        self._panel.copyEditedRequested.connect(self.on_copy_edited)
        self._panel.resetEditedRequested.connect(self.on_reset_edited)

    def ensure_item(self, path: Path) -> ImageItem:
        """Get or create ImageItem."""
        if path not in self._items:
            raw = self._extractor.extract_from_image(path)
            self._items[path] = ImageItem(path=path, prompt_raw=raw, prompt_edited=raw)
        return self._items[path]

    def select_path(self, path: Optional[Path]) -> None:
        """Set current selection."""
        self._current = None
        if path is None:
            self._panel.set_image(None)
            self._panel.raw_edit.setPlainText("")
            self._panel.edited_edit.setPlainText("")
            return

        item = self.ensure_item(path)
        self._current = Selection(path=path, item=item)

        self._panel.set_image(path)
        self._panel.set_template(item.prompt_template_id)
        self._panel.raw_edit.setPlainText(item.prompt_raw)
        self._panel.edited_edit.setPlainText(item.prompt_edited)

    def on_template_changed(self, template_id: str) -> None:
        if self._current is None:
            return
        self._current.item.prompt_template_id = template_id  # type: ignore[assignment]

    def on_reformat_local(self) -> None:
        if self._current is None:
            return
        src = self._panel.raw_edit.toPlainText()
        tpl: TemplateId = self._panel.get_selected_template()
        out = self._analyzer.reformat_local(src, tpl)
        self._panel.edited_edit.setPlainText(out)
        self._current.item.prompt_raw = src
        self._current.item.prompt_edited = out

    def on_reformat_ollama(self) -> None:
        if self._current is None:
            return
        src = self._panel.raw_edit.toPlainText()
        tpl: TemplateId = self._panel.get_selected_template()
        model = self._panel.get_ollama_model()
        instruction = self._panel.get_ollama_instruction()

        signals = LlmSignals()
        signals.done.connect(self._on_llm_done)
        signals.error.connect(self._on_llm_error)

        task = LlmTask(self._analyzer, src, tpl, model, instruction, signals)
        self._pool.start(task)

    def _on_llm_done(self, out: str) -> None:
        if self._current is None:
            return
        self._panel.edited_edit.setPlainText(out)
        self._current.item.prompt_edited = out
        self._current.item.llm_last_output = out

    def _on_llm_error(self, msg: str) -> None:
        QMessageBox.warning(self._panel, "Ollama error", msg)

    def on_copy_edited(self) -> None:
        txt = self._panel.edited_edit.toPlainText()
        QGuiApplication.clipboard().setText(txt)

    def on_reset_edited(self) -> None:
        if self._current is None:
            return
        raw = self._panel.raw_edit.toPlainText()
        self._panel.edited_edit.setPlainText(raw)
        self._current.item.prompt_raw = raw
        self._current.item.prompt_edited = raw
