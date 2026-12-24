# Whiteboard

A polished desktop drawing board built with Python and Tkinter. Create quick sketches, annotate ideas, add shapes and text, then export the canvas as a PNG.

Made by **[numancli](https://github.com/numancli)**.

## Features

- Pen and eraser tools
- Lines, arrows, rectangles, circles, and text
- Object selection, movement, and deletion
- Adjustable brush, eraser, outline, and text sizes
- Fillable shapes and a quick color palette
- Undo and redo
- Zoom, pan, optional grid, and keyboard shortcuts
- Open an image onto the canvas and export drawings to PNG

## Continue editing later

Use **Ctrl+Shift+S** to save an editable `.board` file and **Ctrl+Shift+O** to reopen it. Each shape, text item, stroke and imported image stays separate. Embedded PNGs travel with the drawing. Undo history starts fresh when you reopen. Ctrl+S still exports a flat PNG. The exit prompt saves an editable board. Save the board separately before exporting a PNG if you want both.

Board files support up to 64 MiB, 20,000 objects and 24 million embedded image pixels combined.

## Requirements

- Python 3.10+
- [Pillow](https://pypi.org/project/Pillow/) 12.x

## Run locally

```bash
git clone https://github.com/numancli/WhiteBoard.git
cd WhiteBoard
python -m pip install -r requirements.txt
python app.py
```

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+N` / `Ctrl+O` / `Ctrl+S` | New, open image, save PNG |
| `Ctrl+Z` / `Ctrl+Y` | Undo / redo |
| `P`, `E`, `R`, `C`, `L`, `A`, `T`, `V` | Pen, eraser, rectangle, circle, line, arrow, text, select |
| `G` | Toggle grid |
| `+` / `-` | Zoom in / out |
| `Ctrl+D` | Duplicate selected object |
| `Delete` | Delete selected object |
| `Shift` while drawing | Constrain a shape |

Use the middle mouse button (or right mouse button) to pan the canvas.

## License

[MIT](LICENSE)
