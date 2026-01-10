"""Word wrapping manager for text input."""

import logging 
from typing import List ,Tuple ,Callable 
from dataclasses import dataclass 

from .constants import DIMENSION_BUFFER 

logger =logging .getLogger (__name__ )


@dataclass 
class WrapSegment :
    """A wrapped segment with its text and logical offset."""
    text :str 
    logical_start :int 

    def __len__ (self ):
        return len (self .text )


class WrapManager :
    """Manages word wrapping for text input."""

    def __init__ (self ,get_text_dimensions :Callable [[str ],Tuple [int ,int ]]):
        self .wrapped_lines :List [List [WrapSegment ]]=[[WrapSegment ("",0 )]]
        self .cache_valid =False 
        self ._last_wrap_width =0 
        self ._text_content_hash =""
        self ._get_text_dimensions =get_text_dimensions 

    def invalidate (self ,text_lines :List [str ],wrap_width :int ):
        """Invalidate cache if content or width changed."""
        current_hash ='\n'.join (text_lines )
        if (not self .cache_valid or 
        current_hash !=self ._text_content_hash or 
        self ._last_wrap_width !=wrap_width ):
            self .cache_valid =False 
            self ._text_content_hash =current_hash 
            self ._last_wrap_width =wrap_width 

    def update (self ,text_lines :List [str ],wrap_width :int )->List [List [WrapSegment ]]:
        """Update word wrapping cache."""
        if self .cache_valid :
            return self .wrapped_lines 

        self .wrapped_lines =[]
        for line in text_lines :
            if not line :
                self .wrapped_lines .append ([WrapSegment ("",0 )])
                continue 

            wrapped_segments =self ._wrap_line (line ,wrap_width )
            self .wrapped_lines .append (wrapped_segments )

        self .cache_valid =True 
        self ._last_wrap_width =wrap_width 
        return self .wrapped_lines 

    def _wrap_line (self ,line :str ,max_width :int )->List [WrapSegment ]:
        """Wrap a single line using optimized word wrapping."""
        if not line :
            return [WrapSegment ("",0 )]

        full_width ,_ =self ._get_text_dimensions (line )
        if full_width <=max_width :
            return [WrapSegment (line ,0 )]

        segments :List [WrapSegment ]=[]
        words =line .split (' ')
        current_segment =""
        current_width =0 
        current_logical_start =0 
        logical_pos =0 

        word_widths ={}
        space_width ,_ =self ._get_text_dimensions (' ')

        for word in words :
            if word not in word_widths :
                word_widths [word ]=self ._get_text_dimensions (word )[0 ]

        effective_max_width =max_width -DIMENSION_BUFFER 

        for i ,word in enumerate (words ):
            word_width =word_widths [word ]

            if current_segment :
                test_width =current_width +space_width +word_width 
                test_segment =current_segment +" "+word 
            else :
                test_width =word_width 
                test_segment =word 

            if test_width <=effective_max_width :
                current_segment =test_segment 
                current_width =test_width 
            else :
                if current_segment :
                    segments .append (WrapSegment (current_segment ,current_logical_start ))
                    current_logical_start =logical_pos 
                    if word_width <=effective_max_width :
                        current_segment =word 
                        current_width =word_width 
                    else :
                        word_segments =self ._break_long_word (word ,effective_max_width ,current_logical_start )
                        segments .extend (word_segments [:-1 ])
                        if word_segments :
                            last_seg =word_segments [-1 ]
                            current_segment =last_seg .text 
                            current_logical_start =last_seg .logical_start 
                            current_width =self ._get_text_dimensions (current_segment )[0 ]if current_segment else 0 
                        else :
                            current_segment =""
                            current_width =0 
                else :
                    word_segments =self ._break_long_word (word ,effective_max_width ,current_logical_start )
                    segments .extend (word_segments [:-1 ])
                    if word_segments :
                        last_seg =word_segments [-1 ]
                        current_segment =last_seg .text 
                        current_logical_start =last_seg .logical_start 
                        current_width =self ._get_text_dimensions (current_segment )[0 ]if current_segment else 0 
                    else :
                        current_segment =""
                        current_width =0 

            logical_pos +=len (word )
            if i <len (words )-1 :
                logical_pos +=1 

        if current_segment :
            segments .append (WrapSegment (current_segment ,current_logical_start ))

        return segments if segments else [WrapSegment (line ,0 )]

    def _break_long_word (self ,word :str ,max_width :int ,start_offset :int )->List [WrapSegment ]:
        """Break a word that's too long to fit on one line."""
        if not word :
            return [WrapSegment ("",start_offset )]

        segments :List [WrapSegment ]=[]
        current_chars =""
        current_width =0 
        current_start =start_offset 

        for i ,char in enumerate (word ):
            char_width ,_ =self ._get_text_dimensions (char )
            test_width =current_width +char_width 

            if test_width <=max_width :
                current_chars +=char 
                current_width =test_width 
            else :
                if current_chars :
                    segments .append (WrapSegment (current_chars ,current_start ))
                    current_start =start_offset +i 
                current_chars =char 
                current_width =char_width 

        if current_chars :
            segments .append (WrapSegment (current_chars ,current_start ))

        return segments if segments else [WrapSegment (word ,start_offset )]

    def get_total_display_lines (self )->int :
        """Get total number of display lines including wrapped lines."""
        total =0 
        for segments in self .wrapped_lines :
            if segments :
                total +=len (segments )
        return max (1 ,total )

    def get_segment_text (self ,logical_row :int ,segment_idx :int )->str :
        """Get segment text, handling both old string format and new WrapSegment format."""
        if logical_row >=len (self .wrapped_lines ):
            return ""
        segments =self .wrapped_lines [logical_row ]
        if segment_idx >=len (segments ):
            return ""
        seg =segments [segment_idx ]
        return seg .text if isinstance (seg ,WrapSegment )else seg 

    def get_segment_logical_start (self ,logical_row :int ,segment_idx :int )->int :
        """Get the logical start offset for a segment."""
        if logical_row >=len (self .wrapped_lines ):
            return 0 
        segments =self .wrapped_lines [logical_row ]
        if segment_idx >=len (segments ):
            return 0 
        seg =segments [segment_idx ]
        return seg .logical_start if isinstance (seg ,WrapSegment )else 0 
