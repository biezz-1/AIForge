# AIForge 3D - AI-Powered Blender Assistant

<p align="center">
  <img src="ui/icons/logo.png" alt="AIForge 3D Logo" width="128" height="128">
</p>

<p align="center">
  <strong>AIForge 3D</strong> - Ultimate AI Assistant for Blender 3D Modeling
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#api-setup">API Setup</a>
</p>

---

## Overview

AIForge 3D is a powerful Blender addon that integrates MiniMax AI to provide natural language control of Blender. Create objects, modify scenes, and automate workflows using simple English commands.

## Features

### 🎨 Natural Language Control
- Create objects using plain English
- Modify transformations (move, rotate, scale)
- Apply materials and textures
- Animate objects with keyframes

### 🔍 Scene Query System
- Query objects in your scene
- Filter by type, location, name
- Get detailed information about scene elements

### 💻 Python Code Execution
- Safe sandboxed execution
- Undo/rollback support
- Output capture and display

### 🎬 Animation Tools
- Keyframe creation
- Timeline navigation
- Animation playback control

### 🎨 Shading & Materials
- Create materials
- Node-based editing
- Texture management

### 📸 Rendering & Capture
- Viewport capture
- Camera views
- Render output

## Installation

### Requirements
- Blender 4.0 or higher
- MiniMax API Key

### Steps

1. **Download the addon**
   - Download `aiforge3d.zip` from the releases page

2. **Install in Blender**
   - Open Blender
   - Go to `Edit > Preferences > Add-ons`
   - Click `Install...`
   - Select the `aiforge3d.zip` file
   - Enable the addon checkbox

3. **Restart Blender**
   - Restart Blender for the addon to fully initialize

## API Setup

1. **Get MiniMax API Key**
   - Visit [api.minimaxi.com](https://api.minimaxi.com)
   - Sign up for an account
   - Generate an API key

2. **Configure the Addon**
   - Open Blender
   - Go to View3D > Sidebar (N-panel)
   - Click the `AIForge 3D` tab
   - Click the Settings icon (gear)
   - Enter your API key
   - Click "Save" or "Authenticate"

## Usage

### Basic Commands

```python
# Create objects
"Create a cube at (0, 0, 0)"
"Add a sphere with radius 2"
"Create a torus with major_radius=2, minor_radius=0.5"

# Query scene
"List all objects"
"Show me all mesh objects"
"What is the location of the Camera?"

# Transformations
"Move the cube to (0, 0, 2)"
"Rotate the object by 45 degrees on Z"
"Scale the sphere to 0.5"

# Materials
"Create a red material"
"Assign the material to the cube"
"Create a glass material"

# Animation
"Keyframe at frame 1"
"Animate from frame 1 to 100"
"Go to frame 50"

# Rendering
"Capture the viewport"
"Screenshot from camera"
```

### Code Execution

You can also execute Python code directly:

```
Execute the following code:
import bpy
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
```

## Architecture

```
aiforge3d/
├── __init__.py           # Main addon entry point
├── api/                  # MiniMax API client
├── auth/                 # Authentication management
├── llm/                  # LLM chat & response handling
├── operators/            # Blender operators
├── tools/                # Tool execution system
├── ui/                   # GPU-based UI system
├── utils/                # Utility functions
└── external/             # Third-party libraries
```

## Support

- **Discord**: [Join our community](https://discord.gg/dXAN23NwkM)
- **Website**: [aiforge3d.com](https://aiforge3d.com)
- **GitHub**: [Report issues](https://github.com/aiforge3d/blender-addon)

## License

MIT License - See LICENSE file for details.

---

<p align="center">
  Made with ❤️ by AIForge Team
</p>
