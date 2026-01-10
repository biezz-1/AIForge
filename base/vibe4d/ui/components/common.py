"""
Common utility functions and patterns shared across UI components.
Extracts repeated logic to improve maintainability and reduce duplication.
"""

from typing import Tuple ,Optional 


def calculate_icon_centered_position (container_x :int ,container_y :int ,
container_width :int ,container_height :int ,
icon_size :int )->Tuple [int ,int ]:
    """
    Calculate centered position for an icon within a container.
    
    Args:
        container_x: X position of container
        container_y: Y position of container
        container_width: Width of container
        container_height: Height of container
        icon_size: Size of icon (assumed square)
        
    Returns:
        Tuple of (icon_x, icon_y) for centered position
    """
    padding_x =(container_width -icon_size )//2 
    padding_y =(container_height -icon_size )//2 
    return (container_x +padding_x ,container_y +padding_y )


def calculate_centered_position (container_size :int ,content_size :int )->int :
    """
    Calculate centered position for content within a container (1D).
    
    Args:
        container_size: Size of container (width or height)
        content_size: Size of content (width or height)
        
    Returns:
        Offset from container start to center content
    """
    return (container_size -content_size )//2 


def clamp (value :float ,min_value :float ,max_value :float )->float :
    """
    Clamp a value between min and max bounds.
    
    Args:
        value: Value to clamp
        min_value: Minimum allowed value
        max_value: Maximum allowed value
        
    Returns:
        Clamped value
    """
    return max (min_value ,min (value ,max_value ))


def adjust_color_brightness (color :Tuple [float ,float ,float ,float ],
brightness_factor :float )->Tuple [float ,float ,float ,float ]:
    """
    Adjust color brightness by a factor while preserving alpha.
    
    Args:
        color: RGBA tuple (values 0.0-1.0)
        brightness_factor: Multiplier for RGB values (>1.0 brightens, <1.0 darkens)
        
    Returns:
        New RGBA color tuple
    """
    return tuple (min (c *brightness_factor ,1.0 )for c in color [:3 ])+(color [3 ],)


def adjust_color_alpha (color :Tuple [float ,float ,float ,float ],
alpha_factor :float )->Tuple [float ,float ,float ,float ]:
    """
    Adjust color alpha/opacity while preserving RGB.
    
    Args:
        color: RGBA tuple (values 0.0-1.0)
        alpha_factor: Multiplier for alpha value (>1.0 more opaque, <1.0 more transparent)
        
    Returns:
        New RGBA color tuple
    """
    return color [:3 ]+(min (color [3 ]*alpha_factor ,1.0 ),)


def get_disabled_color (color :Tuple [float ,float ,float ,float ],
brightness_reduction :float =0.5 ,
alpha_reduction :float =0.5 )->Tuple [float ,float ,float ,float ]:
    """
    Convert a color to its disabled state appearance.
    
    Args:
        color: RGBA tuple (values 0.0-1.0)
        brightness_reduction: How much to darken (0.5 = 50% brightness)
        alpha_reduction: How much to make transparent (0.5 = 50% opacity)
        
    Returns:
        Disabled state color
    """
    return tuple (c *brightness_reduction for c in color [:3 ])+(alpha_reduction ,)


def extract_wheel_delta (event_data :dict )->Optional [int ]:
    """
    Extract wheel delta from event data in a standardized way.
    Handles different event data formats (wheel_direction and wheel_delta).
    
    Args:
        event_data: Event data dictionary
        
    Returns:
        Wheel delta (-1 for up, 1 for down) or None if not found
    """
    if 'wheel_direction'in event_data :
        return 1 if event_data ['wheel_direction']=='DOWN'else -1 
    elif 'wheel_delta'in event_data :
        return event_data ['wheel_delta']
    return None 


def truncate_text_with_ellipsis (text :str ,max_length :int ,ellipsis :str ="...")->str :
    """
    Truncate text to maximum length and add ellipsis if needed.
    
    Args:
        text: Text to truncate
        max_length: Maximum length including ellipsis
        ellipsis: String to append when truncating (default "...")
        
    Returns:
        Truncated text with ellipsis if needed
    """
    if len (text )<=max_length :
        return text 

    if max_length <=len (ellipsis ):
        return ellipsis [:max_length ]

    return text [:max_length -len (ellipsis )]+ellipsis 


def get_numeric_value (obj ,attr_name :str ,default =0 ):
    """
    Safely extract numeric value from object attribute.
    Handles properties, callables, and regular attributes.
    
    Args:
        obj: Object to extract value from
        attr_name: Name of attribute
        default: Default value if extraction fails
        
    Returns:
        Numeric value or default
    """
    value =getattr (obj ,attr_name ,default )

    if hasattr (value ,'__get__'):
        return default 

    if callable (value ):
        return value ()

    return value if isinstance (value ,(int ,float ))else default 


def calculate_text_centered_y (container_y :int ,container_height :int ,
font_size :int ,baseline_offset_ratio :float =0.3 )->int :
    """
    Calculate Y position for vertically centered text accounting for baseline.
    
    Args:
        container_y: Y position of container
        container_height: Height of container
        font_size: Font size of text
        baseline_offset_ratio: Ratio to adjust for text baseline (default 0.3)
        
    Returns:
        Y position for text rendering
    """
    center_y =container_y +(container_height //2 )
    baseline_offset =font_size *baseline_offset_ratio 
    return int (center_y -baseline_offset )


class ColorState :
    """Helper class for managing component color states."""

    def __init__ (self ,normal :Tuple [float ,float ,float ,float ],
    hover :Optional [Tuple [float ,float ,float ,float ]]=None ,
    pressed :Optional [Tuple [float ,float ,float ,float ]]=None ,
    disabled :Optional [Tuple [float ,float ,float ,float ]]=None ):
        """
        Initialize color state.
        
        Args:
            normal: Normal state color
            hover: Hover state color (auto-generated if None)
            pressed: Pressed state color (auto-generated if None)
            disabled: Disabled state color (auto-generated if None)
        """
        self .normal =normal 
        self .hover =hover or adjust_color_brightness (normal ,1.1 )
        self .pressed =pressed or adjust_color_brightness (normal ,0.8 )
        self .disabled =disabled or get_disabled_color (normal )

    def get_color (self ,is_disabled :bool =False ,is_pressed :bool =False ,
    is_hovered :bool =False )->Tuple [float ,float ,float ,float ]:
        """
        Get color based on component state.
        
        Args:
            is_disabled: Whether component is disabled
            is_pressed: Whether component is pressed
            is_hovered: Whether component is hovered
            
        Returns:
            Appropriate color for current state
        """
        if is_disabled :
            return self .disabled 
        elif is_pressed :
            return self .pressed 
        elif is_hovered :
            return self .hover 
        else :
            return self .normal 


def safe_cleanup (component ,attr_name :str ='cleanup'):
    """
    Safely call cleanup method on a component if it exists.
    
    Args:
        component: Component to cleanup
        attr_name: Name of cleanup method (default 'cleanup')
    """
    if component and hasattr (component ,attr_name ):
        cleanup_method =getattr (component ,attr_name )
        if callable (cleanup_method ):
            try :
                cleanup_method ()
            except Exception :
                pass 

