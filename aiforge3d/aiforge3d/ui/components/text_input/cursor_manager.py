"""Cursor positioning and navigation manager."""

import logging 
from typing import List ,Tuple ,TYPE_CHECKING 

if TYPE_CHECKING :
    from .wrap_manager import WrapManager ,WrapSegment 

logger =logging .getLogger (__name__ )


class CursorManager :
    """Manages cursor positioning and navigation."""

    def __init__ (self ,wrap_manager :'WrapManager'):
        self .row =0 
        self .col =0 
        self ._wrap_manager =wrap_manager 

    def validate (self ,text_lines :List [str ]):
        """Validate and fix cursor position if invalid."""
        if not text_lines :
            self .row =0 
            self .col =0 
            return 

        if self .row <0 :
            logger .warning (f"Cursor row {self.row} is negative, resetting to 0")
            self .row =0 
        elif self .row >=len (text_lines ):
            logger .warning (f"Cursor row {self.row} out of bounds, clamping to {len(text_lines) - 1}")
            self .row =len (text_lines )-1 

        if self .row <len (text_lines ):
            max_col =len (text_lines [self .row ])
            if self .col <0 :
                logger .warning (f"Cursor col {self.col} is negative, resetting to 0")
                self .col =0 
            elif self .col >max_col :
                logger .warning (f"Cursor col {self.col} out of bounds, clamping to {max_col}")
                self .col =max_col 

    def clamp_to_bounds (self ,text_lines :List [str ]):
        """Clamp cursor to valid text bounds without logging."""
        if not text_lines :
            self .row =0 
            self .col =0 
            return 

        self .row =max (0 ,min (self .row ,len (text_lines )-1 ))
        if self .row <len (text_lines ):
            self .col =max (0 ,min (self .col ,len (text_lines [self .row ])))

    def move_left (self ,text_lines :List [str ]):
        """Move cursor left by one character."""
        if self .col >0 :
            self .col -=1 
        elif self .row >0 :
            self .row -=1 
            self .col =len (text_lines [self .row ])

    def move_right (self ,text_lines :List [str ]):
        """Move cursor right by one character."""
        current_line =text_lines [self .row ]
        if self .col <len (current_line ):
            self .col +=1 
        elif self .row <len (text_lines )-1 :
            self .row +=1 
            self .col =0 

    def move_up (self ,text_lines :List [str ]):
        """Move cursor up by one display line (respecting word wrap)."""
        display_row ,display_col =self .to_display_position (text_lines )
        if display_row >0 :
            new_row ,new_col =self .from_display_position (display_row -1 ,display_col ,text_lines )
            self .row =new_row 
            self .col =new_col 

    def move_down (self ,text_lines :List [str ]):
        """Move cursor down by one display line (respecting word wrap)."""
        display_row ,display_col =self .to_display_position (text_lines )
        total_display_lines =self ._wrap_manager .get_total_display_lines ()
        if display_row <total_display_lines -1 :
            new_row ,new_col =self .from_display_position (display_row +1 ,display_col ,text_lines )
            self .row =new_row 
            self .col =new_col 

    def move_word_left (self ,text_lines :List [str ]):
        """Move cursor left by one word."""
        current_line =text_lines [self .row ]

        while self .col >0 and current_line [self .col -1 ].isspace ():
            self .col -=1 

        while self .col >0 and not current_line [self .col -1 ].isspace ():
            self .col -=1 

    def move_word_right (self ,text_lines :List [str ]):
        """Move cursor right by one word."""
        current_line =text_lines [self .row ]

        while self .col <len (current_line )and not current_line [self .col ].isspace ():
            self .col +=1 

        while self .col <len (current_line )and current_line [self .col ].isspace ():
            self .col +=1 

    def move_to_line_start (self ):
        """Move cursor to start of line."""
        self .col =0 

    def move_to_line_end (self ,text_lines :List [str ]):
        """Move cursor to end of line."""
        self .col =len (text_lines [self .row ])

    def move_to_document_start (self ):
        """Move cursor to start of document."""
        self .row =0 
        self .col =0 

    def move_to_document_end (self ,text_lines :List [str ]):
        """Move cursor to end of document."""
        if text_lines :
            self .row =len (text_lines )-1 
            self .col =len (text_lines [self .row ])
        else :
            self .row =0 
            self .col =0 

    def to_display_position (self ,text_lines :List [str ])->Tuple [int ,int ]:
        """Convert current cursor position to display position considering word wrap."""
        return self .position_to_display (self .row ,self .col ,text_lines )

    def position_to_display (self ,row :int ,col :int ,text_lines :List [str ])->Tuple [int ,int ]:
        """Convert any logical position to display position without modifying cursor state."""
        wrapped_lines =self ._wrap_manager .wrapped_lines 

        row =max (0 ,min (row ,len (text_lines )-1 ))if text_lines else 0 
        if row <len (text_lines ):
            col =max (0 ,min (col ,len (text_lines [row ])))

        display_row =0 
        for line_idx in range (min (row ,len (wrapped_lines ))):
            display_row +=len (wrapped_lines [line_idx ])

        if row <len (wrapped_lines ):
            segments =wrapped_lines [row ]
            if not segments :
                return display_row ,0 

            for seg_idx ,segment in enumerate (segments ):
                seg_logical_start =self ._wrap_manager .get_segment_logical_start (row ,seg_idx )
                seg_text =self ._wrap_manager .get_segment_text (row ,seg_idx )
                seg_logical_end =seg_logical_start +len (seg_text )

                is_last_segment =(seg_idx ==len (segments )-1 )
                if col >=seg_logical_start and (col <=seg_logical_end or is_last_segment ):
                    display_col =col -seg_logical_start 
                    display_col =max (0 ,min (display_col ,len (seg_text )))
                    display_row +=seg_idx 
                    return display_row ,display_col 

        return display_row ,0 

    def from_display_position (self ,display_row :int ,display_col :int ,text_lines :List [str ])->Tuple [int ,int ]:
        """Convert display position back to logical cursor position."""
        wrapped_lines =self ._wrap_manager .wrapped_lines 

        display_row =max (0 ,display_row )
        display_col =max (0 ,display_col )

        current_display_row =0 
        for line_idx ,segments in enumerate (wrapped_lines ):
            if not segments :
                continue 

            line_display_rows =len (segments )
            if current_display_row +line_display_rows >display_row :
                segment_idx =display_row -current_display_row 
                segment_idx =max (0 ,min (segment_idx ,len (segments )-1 ))

                if segment_idx <len (segments ):
                    seg_logical_start =self ._wrap_manager .get_segment_logical_start (line_idx ,segment_idx )
                    seg_text =self ._wrap_manager .get_segment_text (line_idx ,segment_idx )
                    display_col =min (display_col ,len (seg_text ))
                    final_col =seg_logical_start +display_col 

                    if line_idx <len (text_lines ):
                        max_col =len (text_lines [line_idx ])
                        final_col =min (final_col ,max_col )

                    return line_idx ,final_col 

            current_display_row +=line_display_rows 

        if text_lines :
            return len (text_lines )-1 ,len (text_lines [-1 ])
        return 0 ,0 
