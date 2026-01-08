import sqlite3
from datetime import datetime
from fpdf import FPDF
from typing import Optional, List, Dict


class Notebook:
    """
    A class to manage notes in a local SQLite database with features to
    create, read, update, delete notes, mark them as important, and export to PDF.
    """

    def __init__(self, db_path: str):
        """
        Initialize the Notebook instance and set up database connection.
        
        Args:
            db_path: A string representing the file path to the local SQLite database.
        """
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self) -> None:
        """
        Create a table in the database for storing notes if it doesn't exist.
        Fields: id, title, content, is_important, timestamp
        """
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    is_important INTEGER DEFAULT 0,
                    timestamp TEXT NOT NULL
                )
            """)
            self.connection.commit()
        except sqlite3.Error as e:
            raise Exception(f"Error creating table: {e}")

    def add_note(self, title: str, content: str, is_important: bool = False) -> int:
        """
        Insert a new note into the database.
        
        Args:
            title: The title of the note.
            content: The content of the note.
            is_important: A boolean indicating if the note is marked as important.
            
        Returns:
            The ID of the newly created note.
        """
        try:
            timestamp = datetime.now().isoformat()
            self.cursor.execute("""
                INSERT INTO notes (title, content, is_important, timestamp)
                VALUES (?, ?, ?, ?)
            """, (title, content, int(is_important), timestamp))
            self.connection.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            raise Exception(f"Error adding note: {e}")

    def get_note_by_id(self, note_id: int) -> Dict:
        """
        Fetch a single note from the database by its ID.
        
        Args:
            note_id: The ID of the note to retrieve.
            
        Returns:
            A dictionary containing the note details.
        """
        try:
            self.cursor.execute("""
                SELECT id, title, content, is_important, timestamp
                FROM notes
                WHERE id = ?
            """, (note_id,))
            row = self.cursor.fetchone()
            if row:
                return {
                    'id': row['id'],
                    'title': row['title'],
                    'content': row['content'],
                    'is_important': bool(row['is_important']),
                    'timestamp': row['timestamp']
                }
            else:
                raise ValueError(f"Note with id {note_id} not found")
        except sqlite3.Error as e:
            raise Exception(f"Error retrieving note: {e}")

    def get_all_notes(self, only_important: bool = False) -> List[Dict]:
        """
        Retrieve all notes, or only important ones based on the parameter.
        
        Args:
            only_important: If True, fetch only notes marked as important.
            
        Returns:
            A list of dictionaries, each representing a note.
        """
        try:
            if only_important:
                self.cursor.execute("""
                    SELECT id, title, content, is_important, timestamp
                    FROM notes
                    WHERE is_important = 1
                    ORDER BY timestamp DESC
                """)
            else:
                self.cursor.execute("""
                    SELECT id, title, content, is_important, timestamp
                    FROM notes
                    ORDER BY timestamp DESC
                """)
            
            rows = self.cursor.fetchall()
            notes = []
            for row in rows:
                notes.append({
                    'id': row['id'],
                    'title': row['title'],
                    'content': row['content'],
                    'is_important': bool(row['is_important']),
                    'timestamp': row['timestamp']
                })
            return notes
        except sqlite3.Error as e:
            raise Exception(f"Error retrieving notes: {e}")

    def update_note(self, note_id: int, title: Optional[str] = None, 
                   content: Optional[str] = None, is_important: Optional[bool] = None) -> None:
        """
        Update note details based on specified parameters.
        
        Args:
            note_id: The ID of the note to update.
            title: The new title for the note (optional).
            content: The new content for the note (optional).
            is_important: Update the importance status of the note (optional).
        """
        try:
            # First check if note exists
            self.get_note_by_id(note_id)
            
            updates = []
            params = []
            
            if title is not None:
                updates.append('title = ?')
                params.append(title)
            
            if content is not None:
                updates.append('content = ?')
                params.append(content)
            
            if is_important is not None:
                updates.append('is_important = ?')
                params.append(int(is_important))
            
            if updates:
                params.append(note_id)
                query = f"UPDATE notes SET {', '.join(updates)} WHERE id = ?"
                self.cursor.execute(query, params)
                self.connection.commit()
        except sqlite3.Error as e:
            raise Exception(f"Error updating note: {e}")

    def delete_note_by_id(self, note_id: int) -> None:
        """
        Remove the specified note from the database.
        
        Args:
            note_id: The ID of the note to delete.
        """
        try:
            # First check if note exists
            self.get_note_by_id(note_id)
            
            self.cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
            self.connection.commit()
        except sqlite3.Error as e:
            raise Exception(f"Error deleting note: {e}")

    def export_note_to_pdf(self, note_id: int, file_path: str) -> None:
        """
        Export a specified note's title and content as a PDF file.
        
        Args:
            note_id: The ID of the note to export.
            file_path: Destination file path for the exported PDF.
        """
        try:
            note = self.get_note_by_id(note_id)
            
            pdf = FPDF()
            pdf.add_page()
            
            # Set title
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, note['title'], ln=True, align='C')
            pdf.ln(5)
            
            # Add timestamp
            pdf.set_font('Arial', 'I', 10)
            pdf.cell(0, 10, f"Created: {note['timestamp']}", ln=True)
            pdf.ln(5)
            
            # Add important marker if applicable
            if note['is_important']:
                pdf.set_font('Arial', 'B', 12)
                pdf.set_text_color(255, 0, 0)
                pdf.cell(0, 10, '[IMPORTANT]', ln=True)
                pdf.set_text_color(0, 0, 0)
                pdf.ln(5)
            
            # Add content
            pdf.set_font('Arial', '', 12)
            # Handle multi-line content
            pdf.multi_cell(0, 10, note['content'])
            
            # Save PDF
            pdf.output(file_path)
        except Exception as e:
            raise Exception(f"Error exporting note to PDF: {e}")

    def close_connection(self) -> None:
        """
        Close the database connection for the notebook instance.
        Should be called when the notebook is no longer in use.
        """
        try:
            if self.connection:
                self.connection.close()
        except sqlite3.Error as e:
            raise Exception(f"Error closing connection: {e}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close_connection()