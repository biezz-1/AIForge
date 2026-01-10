"""
Image Message Component for displaying images in chat with optional text caption.
"""

import logging
from typing import Optional

from .base import UIComponent
from .image import ImageComponent, ImageFit
from ..coordinates import CoordinateSystem
from ..unified_styles import Styles
from ..component_theming import get_themed_component_style

logger = logging.getLogger(__name__)


class ImageMessageComponent(UIComponent):
    """Component to display an image with optional text in chat messages."""

    def __init__(
        self,
        image_path: str,
        caption: str = "",
        x: int = 0,
        y: int = 0,
        width: int = 200,
        height: int = 150,
        is_ai_response: bool = False
    ):
        super().__init__(x, y, width, height)
        self.image_path = image_path
        self.caption = caption
        self.is_ai_response = is_ai_response
        
        # Apply themed style
        self.style = get_themed_component_style("message")
        if is_ai_response:
            self.style.border_width = 0
            self.style.border_color = (0, 0, 0, 0)
        else:
            self.style.border_width = 1
            self.style.border_color = Styles.Border
        
        self.corner_radius = CoordinateSystem.scale_int(12)
        
        # Image dimensions
        self.image_max_width = CoordinateSystem.scale_int(200)
        self.image_max_height = CoordinateSystem.scale_int(150)
        
        # Create image component
        self.image_component = ImageComponent(
            image_path=image_path,
            x=0,
            y=0,
            width=self.image_max_width,
            height=self.image_max_height,
            fit=ImageFit.COVER,
            corner_radius=CoordinateSystem.scale_int(8)
        )
        
        # Caption text properties
        self.caption_padding = CoordinateSystem.scale_int(8)
        self.caption_font_size = Styles.get_body_font_size()
    
    def set_image(self, image_path: str):
        """Set the image path."""
        self.image_path = image_path
        if self.image_component:
            self.image_component.set_image(image_path)
    
    def set_caption(self, caption: str):
        """Set the caption text."""
        self.caption = caption
    
    def auto_resize_to_content(self, max_width: int):
        """Resize component to fit content."""
        padding = CoordinateSystem.scale_int(self.style.padding)
        
        # Calculate image size
        img_width = min(self.image_max_width, max_width - padding * 2)
        img_height = self.image_max_height
        
        # Update image component size
        self.image_component.set_size(img_width, img_height)
        
        # Calculate total height
        total_height = padding + img_height + padding
        
        # Add caption height if present
        if self.caption:
            import blf
            blf.size(0, self.caption_font_size)
            caption_width, caption_height = blf.dimensions(0, self.caption)
            total_height += caption_height + self.caption_padding
        
        # Set component size
        self.set_size(img_width + padding * 2, int(total_height))
    
    def set_position(self, x: int, y: int):
        """Set position and update child components."""
        super().set_position(x, y)
        
        padding = CoordinateSystem.scale_int(self.style.padding)
        
        # Position image at top of message
        img_y = y + self.bounds.height - padding - self.image_component.bounds.height
        self.image_component.set_position(x + padding, img_y)
    
    def render(self, renderer):
        """Render the image message."""
        if not self.visible:
            return
        
        # Draw background
        bg_color = self.style.background_color
        if self.corner_radius > 0:
            renderer.draw_rounded_rect(self.bounds, bg_color, self.corner_radius)
        else:
            renderer.draw_rect(self.bounds, bg_color)
        
        # Draw border if present
        if self.style.border_width > 0:
            if self.corner_radius > 0:
                renderer.draw_rounded_rect_outline(
                    self.bounds, 
                    self.style.border_color,
                    self.style.border_width,
                    self.corner_radius
                )
            else:
                renderer.draw_rect_outline(self.bounds, self.style.border_color, self.style.border_width)
        
        # Render image
        self.image_component.render(renderer)
        
        # Render caption if present
        if self.caption:
            padding = CoordinateSystem.scale_int(self.style.padding)
            text_x = self.bounds.x + padding
            text_y = self.bounds.y + padding
            renderer.draw_text(
                self.caption,
                text_x,
                text_y,
                self.caption_font_size,
                self.style.text_color
            )
    
    def cleanup(self):
        """Clean up resources."""
        if self.image_component:
            self.image_component.cleanup()
