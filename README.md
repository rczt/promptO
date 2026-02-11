# Prompt Management Tool (PyQt6)

A scalable (Qt MVC) image gallery + prompt panel:
- Left: QListView IconMode gallery with async thumbnail loading
- Right: prompt raw/edited + template reformat (local or via Ollama)

## Install

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python -m app.main
```

## Notes
- PNG prompt extraction uses `app/external/load_image_prompt.py` (ComfyUI metadata).
- Ollama must be running locally (default: http://localhost:11434).
