"""The top-bar search pops over the page; the background can be chosen."""
from app import db

def _add_library(app):
    with app.app_context():
        db.execute("INSERT INTO show (id, name, overview) VALUES (1, 'Alpha Mist', 'Quiet harbour')")
        db.execute("INSERT INTO show (id, name, overview) VALUES (2, 'Beta', 'A mist rolls in')")
        db.execute("INSERT INTO show (id, name, overview) VALUES (3, 'Gamma', 'Nothing')")
        db.execute("INSERT INTO movie (id, title, overview) VALUES (4, 'Mist 100%', 'x')")
        for sid in (1, 2, 3):
            db.execute("INSERT INTO tracked_show (show_id, added_at) VALUES (?, '2026-01-01')", (sid,))
        db.execute("INSERT INTO tracked_movie (movie_id, added_at) VALUES (4, '2026-01-01')")

def test_titles_first_then_notes(app, signed_in):
    _add_library(app)
    data = signed_in.get("/search/quick?q=mist").get_json()
    assert [i["title"] for i in data["titles"]] == ["Alpha Mist", "Mist 100%"]
    assert [i["title"] for i in data["notes"]] == ["Beta"]
    assert data["titles"][0]["url"] == "/show/1"

def test_percent_is_not_a_wildcard(app, signed_in):
    _add_library(app)
    data = signed_in.get("/search/quick?q=%25").get_json()
    assert [i["title"] for i in data["titles"]] == ["Mist 100%"]

def test_empty_term_finds_nothing(signed_in):
    assert signed_in.get("/search/quick?q=").get_json() == {"titles": [], "notes": []}

def test_background_is_saved_and_unknown_ignored(signed_in):
    signed_in.post("/settings/theme", data={"theme": "brown"})
    assert 'data-theme="brown"' in signed_in.get("/").get_data(as_text=True)
    signed_in.post("/settings/theme", data={"theme": "nonsense"})
    assert 'data-theme="brown"' in signed_in.get("/").get_data(as_text=True)
