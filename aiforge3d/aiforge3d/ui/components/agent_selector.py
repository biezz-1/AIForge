from .dropdown import ModelDropdown
from ..unified_styles import Styles
from ..component_theming import get_themed_component_style

class AgentDropdown(ModelDropdown):
    def __init__(self, x=0, y=0, width=150, height=22, on_change=None):
        options = ["Orchestrator", "Generalist", "Modeler", "Shading Expert", "Animator", "Director"]
        super().__init__(options, x, y, width, height, on_change=on_change)
        self.style = get_themed_component_style("input")
        # Customizing the dropdown appearance if needed
        self.placeholder = "Select Specialist..."

    def _select_option(self, index: int):
        super()._select_option(index)
        # We can add mapping here if display name differs from internal name
        # But for now, we'll handle the mapping in the view/callback
