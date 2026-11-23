from day44_models import Day44Note
from day52_schemas import NoteOut , NotePage


def test_note_out_from_orm():
    note = Day44Note(
        id = 10,
        title = "Python"
    )

    result = NoteOut.model_validate(note)

    assert result.id == 10
    assert result.title == "Python"

def test_note_page():
    note = NoteOut(
        id = 1,
        title = "FastAPI"
    
    )

    page = NotePage(
        items = [note],
        total = 15,
        skip = 0,
        limit = 1
    )

    assert page.total == 15
    assert page.items[0].title == "FastAPI"