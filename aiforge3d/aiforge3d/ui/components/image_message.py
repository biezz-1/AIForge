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

        if self.caption:
            # Use MarkdownMessageComponent for caption to handle wrapping and formatting
            from .markdown_message import MarkdownMessageComponent

            
            self.caption_component = MarkdownMessageComponent(markdown_text=self.caption)
            # Remove default styling of the inner component so it blends in
            self.caption_component.style.background_color = (0, 0, 0, 0)
            self.caption_component.style.border_width = 0
            self.caption_component.padding = 0
            self.caption_component.padding_vertical = 0
        else:
            self.caption_component = None
    
    def set_image(self, image_path: str):
        """Set the image path."""
        self.image_path = image_path
        if self.image_component:
            self.image_component.set_image(image_path)
    
    def set_caption(self, caption: str):
        """Set the caption text."""
        self.caption = caption
        
        if self.caption:
            if not self.caption_component:
                from .markdown_message import MarkdownMessageComponent
                self.caption_component = MarkdownMessageComponent(markdown_text=caption)
                self.caption_component.style.background_color = (0, 0, 0, 0)
                self.caption_component.style.border_width = 0
                self.caption_component.padding = 0
                self.caption_component.padding_vertical = 0
            else:
                self.caption_component.set_markdown(caption)
    
    def auto_resize_to_content(self, max_width: int):
        """Resize component to fit content."""
        padding = CoordinateSystem.scale_int(self.style.padding)
        inner_width = max(1, max_width - padding * 2)
        
        # 1. Image Dimensions
        # Allow default image height (scaled)
        img_width = min(self.image_max_width, inner_width)
        
        # Default height
        img_height = self.image_max_height
        
        # Try to get actual aspect ratio from component if loaded
        if self.image_component.image_loaded and self.image_component.image_width > 0 and self.image_component.image_height > 0:
            aspect = self.image_component.image_height / self.image_component.image_width
            calculated_height = int(img_width * aspect)
            # Clamp height to max
            img_height = min(calculated_height, self.image_max_height)
            
        self.image_component.set_size(img_width, img_height)
        
        # 2. Caption Dimensions
        caption_height = 0
        if self.caption and self.caption_component:
            # Calculate required size for caption
            req_w, req_h = self.caption_component.calculate_required_size(inner_width)
            # Markdown component needs explicit size setting
            self.caption_component.set_size(inner_width, max(req_h, 20)) # Min height safety
            caption_height = self.caption_component.bounds.height
            
            # Ensure styling is transparent
            self.caption_component.style.background_color = (0, 0, 0, 0)
            self.caption_component.style.border_width = 0
            self.caption_component.padding = 0
            self.caption_component.padding_vertical = 0

        # 3. Total Height Calculation (Stack Up)
        # [Padding]
        # [Image]      <- Padding
        # [Caption]    <- Padding
        # [Padding]    <- Bottom
        
        total_height = padding + img_height + padding
        if caption_height > 0:
            total_height += caption_height + self.caption_padding
            
        final_width = max(img_width + padding * 2, inner_width + padding * 2)
        self.set_size(final_width, int(total_height))

    def set_position(self, x: int, y: int):
        """Set position and update child components."""
        super().set_position(x, y)
        
        padding = CoordinateSystem.scale_int(self.style.padding)
        
        # --- Layout Calculation (Stack Up) ---
        # Y=0 is Bottom. We stack upwards.
        
        current_y = y + padding
        
        # 1. Caption (Bottom)
        if self.caption and self.caption_component:
            self.caption_component.set_position(x + padding, current_y)
            current_y += self.caption_component.bounds.height + self.caption_padding
            
        # 2. Image (Above Caption)
        self.image_component.set_position(x + padding, current_y)
    
    def render(self, renderer):
        """Render the image message."""
        if not self.visible:
            return
            
        # --- CRITICAL FIX: RECALCULATE POSITIONS ---
        # ui_factory modifies self.bounds.y directly without calling set_position().
        # We must align children to the CURRENT self.bounds before rendering.
        
        padding = CoordinateSystem.scale_int(self.style.padding)
        current_y = self.bounds.y + padding
        current_x = self.bounds.x + padding
        
        # 1. Update Caption Position
        if self.caption and self.caption_component:
            # Caption is at bottom
            self.caption_component.set_position(current_x, current_y)
            current_y += self.caption_component.bounds.height + self.caption_padding
            
        # 2. Update Image Position
        # Image is stacked above caption
        self.image_component.set_position(current_x, current_y)
        
        
        # --- RENDER PASS ---
        
        # Draw background
        bg_color = self.style.background_color
        if self.corner_radius > 0:
            renderer.draw_rounded_rect(self.bounds, bg_color, self.corner_radius)
        else:
            renderer.draw_rect(self.bounds, bg_color)
        
        # Draw border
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
        
        # Render Children
        # Now that they are aligned, we can just call render()
        # We remove the Direct Render hack because set_position() is now being called correctly
        # relative to the dynamic parent bounds.
        self.image_component.render(renderer)
        if self.caption and self.caption_component:
            self.caption_component.render(renderer)

    def cleanup(self):
        """Clean up resources."""
        if self.image_component:
            self.image_component.cleanup()
