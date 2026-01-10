"""
Tool definitions for MiniMax AI tools.
"""

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "execute_code",
            "description": "Executes Python code directly in Blender. Use this for modeling, shading, lighting, and any other operations. The code has access to the 'bpy' module and the current 'context'. Returns a status and console output.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The Python code to execute."
                    }
                },
                "required": ["code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_scene",
            "description": "Queries the current Blender scene using a SQL-like syntax to find objects, materials, lights, etc. Example: SELECT name, location FROM objects WHERE type='MESH'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expr": {
                        "type": "string",
                        "description": "The SQL-like query expression."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return.",
                        "default": 100
                    }
                },
                "required": ["expr"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "render",
            "description": "Renders the current scene from the active camera and returns the image data (captured as a base64 URI).",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "screenshot_viewport",
            "description": "Takes a screenshot of the Blender 3D viewport and returns the image data.",
            "parameters": {
                "type": "object",
                "properties": {
                    "shading_mode": {
                        "type": "string",
                        "description": "Optional shading mode override (e.g., 'WIREFRAME', 'SOLID', 'MATERIAL', 'RENDERED').",
                        "enum": ["WIREFRAME", "SOLID", "MATERIAL", "RENDERED"]
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "undo",
            "description": "Undoes the last operation(s) in Blender.",
            "parameters": {
                "type": "object",
                "properties": {
                    "steps": {
                        "type": "integer",
                        "description": "Number of steps to undo.",
                        "default": 1
                    }
                }
            }
        }
    }
]
