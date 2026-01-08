import unittest
import sqlite3
import os
import tempfile
from datetime import datetime
import sys

try:
    from notes import Notebook
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from notes import Notebook


class TestNotebook(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db')
        self.temp_db.close()
        self.db_path = self.temp_db.name
        self.notebook = Notebook(self.db_path)

    def tearDown(self):
        self.notebook.close_connection()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_init_creates_database(self):
        self.assertTrue(os.path.exists(self.db_path))
        self.assertIsNotNone(self.notebook.connection)
        self.assertIsNotNone(self.notebook.cursor)

    def test_create_table(self):
        cursor = self.notebook.cursor
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='notes'")
        result = cursor.fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'notes')

    def test_create_table_idempotent(self):
        try:
            self.notebook.create_table()
            self.notebook.create_table()
        except Exception as e:
            self.fail(f"create_table() raised {e} unexpectedly!")

    def test_add_note_basic(self):
        note_id = self.notebook.add_note("Test Title", "Test Content")
        self.assertIsInstance(note_id, int)
        self.assertGreater(note_id, 0)

    def test_add_note_with_importance(self):
        note_id = self.notebook.add_note("Important Note", "Important Content", is_important=True)
        note = self.notebook.get_note_by_id(note_id)
        self.assertTrue(note['is_important'])

    def test_add_note_without_importance(self):
        note_id = self.notebook.add_note("Regular Note", "Regular Content")
        note = self.notebook.get_note_by_id(note_id)
        self.assertFalse(note['is_important'])

    def test_add_note_has_timestamp(self):
        note_id = self.notebook.add_note("Test", "Content")
        note = self.notebook.get_note_by_id(note_id)
        self.assertIn('timestamp', note)
        try:
            datetime.fromisoformat(note['timestamp'])
        except ValueError:
            self.fail("Timestamp is not in ISO format")

    def test_get_note_by_id_exists(self):
        note_id = self.notebook.add_note("Title", "Content")
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['id'], note_id)
        self.assertEqual(note['title'], "Title")
        self.assertEqual(note['content'], "Content")

    def test_get_note_by_id_not_exists(self):
        with self.assertRaises(ValueError) as context:
            self.notebook.get_note_by_id(9999)
        self.assertIn("not found", str(context.exception))

    def test_get_all_notes_empty(self):
        notes = self.notebook.get_all_notes()
        self.assertEqual(len(notes), 0)
        self.assertIsInstance(notes, list)

    def test_get_all_notes_multiple(self):
        self.notebook.add_note("Note 1", "Content 1")
        self.notebook.add_note("Note 2", "Content 2")
        self.notebook.add_note("Note 3", "Content 3")
        notes = self.notebook.get_all_notes()
        self.assertEqual(len(notes), 3)

    def test_get_all_notes_ordering(self):
        import time
        id1 = self.notebook.add_note("First", "Content 1")
        time.sleep(0.01)
        id2 = self.notebook.add_note("Second", "Content 2")
        notes = self.notebook.get_all_notes()
        self.assertEqual(notes[0]['id'], id2)
        self.assertEqual(notes[1]['id'], id1)

    def test_get_all_notes_only_important(self):
        self.notebook.add_note("Regular 1", "Content 1", is_important=False)
        self.notebook.add_note("Important 1", "Content 2", is_important=True)
        self.notebook.add_note("Regular 2", "Content 3", is_important=False)
        self.notebook.add_note("Important 2", "Content 4", is_important=True)
        important_notes = self.notebook.get_all_notes(only_important=True)
        self.assertEqual(len(important_notes), 2)
        for note in important_notes:
            self.assertTrue(note['is_important'])

    def test_update_note_title(self):
        note_id = self.notebook.add_note("Old Title", "Content")
        self.notebook.update_note(note_id, title="New Title")
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['title'], "New Title")
        self.assertEqual(note['content'], "Content")

    def test_update_note_content(self):
        note_id = self.notebook.add_note("Title", "Old Content")
        self.notebook.update_note(note_id, content="New Content")
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['content'], "New Content")
        self.assertEqual(note['title'], "Title")

    def test_update_note_importance(self):
        note_id = self.notebook.add_note("Title", "Content", is_important=False)
        self.notebook.update_note(note_id, is_important=True)
        note = self.notebook.get_note_by_id(note_id)
        self.assertTrue(note['is_important'])

    def test_update_note_multiple_fields(self):
        note_id = self.notebook.add_note("Old Title", "Old Content", is_important=False)
        self.notebook.update_note(note_id, title="New Title", content="New Content", is_important=True)
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['title'], "New Title")
        self.assertEqual(note['content'], "New Content")
        self.assertTrue(note['is_important'])

    def test_update_note_not_exists(self):
        with self.assertRaises(ValueError):
            self.notebook.update_note(9999, title="New Title")

    def test_update_note_no_fields(self):
        note_id = self.notebook.add_note("Title", "Content")
        original_note = self.notebook.get_note_by_id(note_id)
        self.notebook.update_note(note_id)
        updated_note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(original_note, updated_note)

    def test_delete_note_by_id_exists(self):
        note_id = self.notebook.add_note("Title", "Content")
        self.notebook.delete_note_by_id(note_id)
        with self.assertRaises(ValueError):
            self.notebook.get_note_by_id(note_id)

    def test_delete_note_by_id_not_exists(self):
        with self.assertRaises(ValueError):
            self.notebook.delete_note_by_id(9999)

    def test_delete_note_reduces_count(self):
        self.notebook.add_note("Note 1", "Content 1")
        note_id = self.notebook.add_note("Note 2", "Content 2")
        self.notebook.add_note("Note 3", "Content 3")
        self.assertEqual(len(self.notebook.get_all_notes()), 3)
        self.notebook.delete_note_by_id(note_id)
        self.assertEqual(len(self.notebook.get_all_notes()), 2)

    def test_export_note_to_pdf_basic(self):
        note_id = self.notebook.add_note("PDF Title", "PDF Content")
        temp_pdf = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pdf')
        temp_pdf.close()
        pdf_path = temp_pdf.name
        try:
            self.notebook.export_note_to_pdf(note_id, pdf_path)
            self.assertTrue(os.path.exists(pdf_path))
            self.assertGreater(os.path.getsize(pdf_path), 0)
        finally:
            if os.path.exists(pdf_path):
                os.unlink(pdf_path)

    def test_export_note_to_pdf_important(self):
        note_id = self.notebook.add_note("Important PDF", "Important Content", is_important=True)
        temp_pdf = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pdf')
        temp_pdf.close()
        pdf_path = temp_pdf.name
        try:
            self.notebook.export_note_to_pdf(note_id, pdf_path)
            self.assertTrue(os.path.exists(pdf_path))
        finally:
            if os.path.exists(pdf_path):
                os.unlink(pdf_path)

    def test_export_note_to_pdf_multiline_content(self):
        multiline_content = """This is line 1
This is line 2
This is line 3"""
        note_id = self.notebook.add_note("Multiline Note", multiline_content)
        temp_pdf = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pdf')
        temp_pdf.close()
        pdf_path = temp_pdf.name
        try:
            self.notebook.export_note_to_pdf(note_id, pdf_path)
            self.assertTrue(os.path.exists(pdf_path))
        finally:
            if os.path.exists(pdf_path):
                os.unlink(pdf_path)

    def test_export_note_to_pdf_not_exists(self):
        temp_pdf = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pdf')
        temp_pdf.close()
        pdf_path = temp_pdf.name
        try:
            with self.assertRaises(Exception):
                self.notebook.export_note_to_pdf(9999, pdf_path)
        finally:
            if os.path.exists(pdf_path):
                os.unlink(pdf_path)

    def test_close_connection(self):
        self.notebook.close_connection()
        with self.assertRaises(Exception):
            self.notebook.add_note("Title", "Content")

    def test_context_manager_enter(self):
        with Notebook(self.db_path) as nb:
            self.assertIsNotNone(nb.connection)
            note_id = nb.add_note("Context Test", "Content")
            self.assertGreater(note_id, 0)

    def test_context_manager_exit(self):
        temp_db2 = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db')
        temp_db2.close()
        db_path2 = temp_db2.name
        try:
            with Notebook(db_path2) as nb:
                nb.add_note("Test", "Content")
        finally:
            if os.path.exists(db_path2):
                os.unlink(db_path2)

    def test_database_integrity_after_operations(self):
        note_id1 = self.notebook.add_note("Title 1", "Content 1")
        note_id2 = self.notebook.add_note("Title 2", "Content 2", is_important=True)
        self.notebook.update_note(note_id1, title="Updated Title")
        self.notebook.delete_note_by_id(note_id2)
        remaining_notes = self.notebook.get_all_notes()
        self.assertEqual(len(remaining_notes), 1)
        self.assertEqual(remaining_notes[0]['title'], "Updated Title")

    def test_special_characters_in_content(self):
        special_content = "Special chars: @#$%^&*(){}[]|\<>?/~`"
        note_id = self.notebook.add_note("Special", special_content)
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['content'], special_content)

    def test_empty_title_and_content(self):
        note_id = self.notebook.add_note("", "")
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['title'], "")
        self.assertEqual(note['content'], "")

    def test_very_long_content(self):
        long_content = "A" * 10000
        note_id = self.notebook.add_note("Long", long_content)
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(len(note['content']), 10000)

    def test_unicode_characters(self):
        unicode_content = "Hello 世界 🌍 émojis"
        note_id = self.notebook.add_note("Unicode", unicode_content)
        note = self.notebook.get_note_by_id(note_id)
        self.assertEqual(note['content'], unicode_content)

    def test_update_importance_to_false(self):
        note_id = self.notebook.add_note("Title", "Content", is_important=True)
        self.notebook.update_note(note_id, is_important=False)
        note = self.notebook.get_note_by_id(note_id)
        self.assertFalse(note['is_important'])


if __name__ == '__main__':
    unittest.main()