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
