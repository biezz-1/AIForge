"""State classes for text input component."""

from dataclasses import dataclass 
from typing import List 


@dataclass 
class TextSelection :
    """Represents a text selection range."""
    start_row :int =0 
    start_col :int =0 
    end_row :int =0 
    end_col :int =0 
    active :bool =False 

    def clear (self ):
        """Clear the selection."""
        self .active =False 
        self .start_row =self .start_col =self .end_row =self .end_col =0 

    def set (self ,start_row :int ,start_col :int ,end_row :int ,end_col :int ):
        """Set selection bounds, ensuring start comes before end."""
        if (start_row ,start_col )>(end_row ,end_col ):
            start_row ,start_col ,end_row ,end_col =end_row ,end_col ,start_row ,start_col 

        self .start_row ,self .start_col =start_row ,start_col 
        self .end_row ,self .end_col =end_row ,end_col 
        self .active =True 

    def contains (self ,row :int ,col :int )->bool :
        """Check if position is within selection."""
        if not self .active :
            return False 
        return (self .start_row ,self .start_col )<=(row ,col )<(self .end_row ,self .end_col )

    def is_single_line (self )->bool :
        """Check if selection is within a single line."""
        return self .start_row ==self .end_row 

    def copy (self )->'TextSelection':
        """Create a copy of this selection."""
        return TextSelection (
        self .start_row ,
        self .start_col ,
        self .end_row ,
        self .end_col ,
        self .active 
        )


@dataclass 
class TextState :
    """Represents a snapshot of text state for undo/redo."""
    text_lines :List [str ]
    cursor_row :int 
    cursor_col :int 
    selection :TextSelection 

    def copy (self )->'TextState':
        """Create a deep copy of this state."""
        return TextState (
        text_lines =self .text_lines .copy (),
        cursor_row =self .cursor_row ,
        cursor_col =self .cursor_col ,
        selection =self .selection .copy ()
        )
