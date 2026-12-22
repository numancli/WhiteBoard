from unittest.mock import Mock

from app import HistoryCommand, Shape, WhiteboardApp


def board():
    app = WhiteboardApp.__new__(WhiteboardApp)
    app.root = app.status_text = app.canvas = Mock()
    app.canvas.winfo_width.return_value = app.canvas.winfo_height.return_value = 100
    app.zoom = 1
    app.clear_selection = Mock()
    app.history = []
    app.history_index = app.saved_index = 0
    return app


def test_new_branch_does_not_inherit_saved_state():
    app = board()
    command = HistoryCommand(Mock(), Mock())
    app.add_history(command)
    app.saved_index = 1
    app.undo()
    app.redo()
    assert not app.is_modified()
    app.undo()
    app.add_history(command)
    assert app.is_modified()


def test_export_in_all_drag_directions():
    app = board()
    for kind in ("rectangle", "ellipse"):
        for x in (10, 70):
            for y in (10, 70):
                app.shapes = [Shape(kind, [x, y, 80-x, 80-y], "black", 2, fill="red")]
                assert app.render_image().getpixel((40, 40)) == (255, 0, 0)


def test_duplicate_has_independent_coordinates_and_history():
    app = board()
    app.create_item = app.update_selection_box = Mock()
    app.move_start = None
    original = Shape("line", [1, 2, 3, 4], "red", 2)
    app.selected = original
    app.shapes = [original]
    app.duplicate_selected()
    assert app.selected.coords == [21, 22, 23, 24]
    assert original.coords == [1, 2, 3, 4]
    app.undo()
    assert app.shapes == [original]
    app.redo()
    assert len(app.shapes) == 2


def test_project_roundtrip_preserves_images_and_editable_objects(tmp_path):
    from PIL import Image
    from project import load_project, save_project

    path = tmp_path / "drawing.board"
    shapes = [
        Shape("image", [20, 20], "#000000", 1, image=Image.new("RGBA", (3, 4), (4, 5, 6, 80))),
        Shape("freehand", [1, 2, 3.5, 4, 5, 6], "white", 12),
        Shape("text", [4, 6], "#123456", 1, text="Hello 世界", font_size=24),
    ]
    save_project(path, shapes)
    restored = [Shape(**row) for row in load_project(path)]
    assert restored[0].image.getpixel((1, 1)) == (4, 5, 6, 80)
    assert restored[1:] == shapes[1:]
    assert all(s.item_id is None for s in restored)


def test_invalid_project_does_not_destroy_saved_copy(tmp_path):
    import pytest
    from project import load_project, save_project

    path = tmp_path / "drawing.board"
    save_project(path, [])
    with pytest.raises(ValueError):
        save_project(path, [Shape("line", [1, 2, float("nan"), 4], "black", 1)])
    assert load_project(path) == []
    path.write_text('{"version": 1, "shapes": [{"kind": "image", "path": "/tmp/foo"}]}')
    with pytest.raises(ValueError):
        load_project(path)


def test_cancel_exit_save_keeps_unsaved_board_open():
    from unittest.mock import patch

    app = board()
    app.add_history(HistoryCommand(Mock(), Mock()))
    with patch("app.messagebox.askyesnocancel", return_value=True), \
         patch("app.filedialog.asksaveasfilename", return_value=""):
        app.on_exit()
    app.root.destroy.assert_not_called()
    assert app.is_modified()
