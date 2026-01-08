import gradio as gr
from notes import Notebook
import os

# Initialize the notebook with a local database
notebook = Notebook("notes.db")

def add_note_handler(title, content, is_important):
    """Handler for adding a new note"""
    try:
        if not title or not content:
            return "Error: Title and content are required", get_notes_list()
        
        note_id = notebook.add_note(title, content, is_important)
        return f"Note added successfully with ID: {note_id}", get_notes_list()
    except Exception as e:
        return f"Error: {str(e)}", get_notes_list()

def get_notes_list():
    """Get a formatted list of all notes"""
    try:
        notes = notebook.get_all_notes()
        if not notes:
            return "No notes available"
        
        notes_text = []
        for note in notes:
            important_marker = "⭐ " if note['is_important'] else ""
            notes_text.append(f"{important_marker}ID: {note['id']} | {note['title']}\n{note['content'][:50]}...\n---")
        
        return "\n".join(notes_text)
    except Exception as e:
        return f"Error: {str(e)}"

def get_note_details(note_id):
    """Get details of a specific note"""
    try:
        if not note_id:
            return "", "", False, ""
        
        note = notebook.get_note_by_id(int(note_id))
        return note['title'], note['content'], note['is_important'], f"Created: {note['timestamp']}"
    except Exception as e:
        return "", "", False, f"Error: {str(e)}"

def update_note_handler(note_id, title, content, is_important):
    """Handler for updating an existing note"""
    try:
        if not note_id:
            return "Error: Note ID is required", get_notes_list()
        
        notebook.update_note(int(note_id), title, content, is_important)
        return f"Note {note_id} updated successfully", get_notes_list()
    except Exception as e:
        return f"Error: {str(e)}", get_notes_list()

def delete_note_handler(note_id):
    """Handler for deleting a note"""
    try:
        if not note_id:
            return "Error: Note ID is required", get_notes_list()
        
        notebook.delete_note_by_id(int(note_id))
        return f"Note {note_id} deleted successfully", get_notes_list()
    except Exception as e:
        return f"Error: {str(e)}", get_notes_list()

def export_note_handler(note_id):
    """Handler for exporting a note to PDF"""
    try:
        if not note_id:
            return "Error: Note ID is required"
        
        file_path = f"note_{note_id}.pdf"
        notebook.export_note_to_pdf(int(note_id), file_path)
        return f"Note exported successfully to {file_path}"
    except Exception as e:
        return f"Error: {str(e)}"

def view_important_notes():
    """Get a formatted list of important notes only"""
    try:
        notes = notebook.get_all_notes(only_important=True)
        if not notes:
            return "No important notes available"
        
        notes_text = []
        for note in notes:
            notes_text.append(f"⭐ ID: {note['id']} | {note['title']}\n{note['content'][:50]}...\n---")
        
        return "\n".join(notes_text)
    except Exception as e:
        return f"Error: {str(e)}"

def load_note_for_edit(note_id):
    """Load note details for editing"""
    try:
        if not note_id:
            return "", "", False, "Please enter a Note ID"
        
        note = notebook.get_note_by_id(int(note_id))
        return note['title'], note['content'], note['is_important'], f"Loaded note {note_id}"
    except Exception as e:
        return "", "", False, f"Error: {str(e)}"

# Create the Gradio interface
with gr.Blocks(title="Simple Notepad") as app:
    gr.Markdown("# 📝 Simple Notepad")
    gr.Markdown("A simple notepad application to manage your notes with local storage and PDF export.")
    
    with gr.Tab("Add Note"):
        gr.Markdown("### Create a New Note")
        add_title = gr.Textbox(label="Title", placeholder="Enter note title")
        add_content = gr.Textbox(label="Content", placeholder="Enter note content", lines=5)
        add_important = gr.Checkbox(label="Mark as Important", value=False)
        add_button = gr.Button("Add Note", variant="primary")
        add_status = gr.Textbox(label="Status", interactive=False)
        add_notes_display = gr.Textbox(label="All Notes", lines=10, interactive=False)
        
        add_button.click(
            fn=add_note_handler,
            inputs=[add_title, add_content, add_important],
            outputs=[add_status, add_notes_display]
        )
    
    with gr.Tab("View Notes"):
        gr.Markdown("### All Notes")
        view_refresh_button = gr.Button("Refresh Notes List")
        view_notes_display = gr.Textbox(label="All Notes", lines=15, interactive=False, value=get_notes_list())
        
        gr.Markdown("### View Important Notes Only")
        view_important_button = gr.Button("Show Important Notes")
        important_notes_display = gr.Textbox(label="Important Notes", lines=10, interactive=False)
        
        view_refresh_button.click(
            fn=get_notes_list,
            inputs=[],
            outputs=[view_notes_display]
        )
        
        view_important_button.click(
            fn=view_important_notes,
            inputs=[],
            outputs=[important_notes_display]
        )
    
    with gr.Tab("Edit Note"):
        gr.Markdown("### Edit an Existing Note")
        edit_note_id = gr.Number(label="Note ID", precision=0)
        edit_load_button = gr.Button("Load Note")
        edit_title = gr.Textbox(label="Title", placeholder="Enter note title")
        edit_content = gr.Textbox(label="Content", placeholder="Enter note content", lines=5)
        edit_important = gr.Checkbox(label="Mark as Important", value=False)
        edit_update_button = gr.Button("Update Note", variant="primary")
        edit_status = gr.Textbox(label="Status", interactive=False)
        edit_notes_display = gr.Textbox(label="All Notes", lines=10, interactive=False)
        
        edit_load_button.click(
            fn=load_note_for_edit,
            inputs=[edit_note_id],
            outputs=[edit_title, edit_content, edit_important, edit_status]
        )
        
        edit_update_button.click(
            fn=update_note_handler,
            inputs=[edit_note_id, edit_title, edit_content, edit_important],
            outputs=[edit_status, edit_notes_display]
        )
    
    with gr.Tab("Delete Note"):
        gr.Markdown("### Delete a Note")
        delete_note_id = gr.Number(label="Note ID to Delete", precision=0)
        delete_button = gr.Button("Delete Note", variant="stop")
        delete_status = gr.Textbox(label="Status", interactive=False)
        delete_notes_display = gr.Textbox(label="All Notes", lines=10, interactive=False)
        
        delete_button.click(
            fn=delete_note_handler,
            inputs=[delete_note_id],
            outputs=[delete_status, delete_notes_display]
        )
    
    with gr.Tab("Export to PDF"):
        gr.Markdown("### Export Note to PDF")
        export_note_id = gr.Number(label="Note ID to Export", precision=0)
        export_button = gr.Button("Export to PDF", variant="primary")
        export_status = gr.Textbox(label="Status", interactive=False)
        
        export_button.click(
            fn=export_note_handler,
            inputs=[export_note_id],
            outputs=[export_status]
        )

if __name__ == "__main__":
    app.launch()