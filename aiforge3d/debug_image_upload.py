# Debug script untuk menguji image upload
# Jalankan script ini di Blender Scripting tab

import bpy
import os

print("=" * 50)
print("AIForge 3D - Image Upload Debug Test")
print("=" * 50)

# 1. Check if the property exists
if hasattr(bpy.context.scene, 'vibe4d_chat_image_path'):
    current_path = bpy.context.scene.vibe4d_chat_image_path
    print(f"[OK] Property exists. Current value: '{current_path}'")
else:
    print("[ERROR] Property 'vibe4d_chat_image_path' does NOT exist!")
    print("       Make sure the addon is installed and enabled.")

# 2. Check if the model property exists
if hasattr(bpy.context.scene, 'vibe4d_model'):
    current_model = bpy.context.scene.vibe4d_model
    print(f"[OK] Model property exists. Current value: '{current_model}'")
    if current_model == "MiniMax-Text-01":
        print("     [GOOD] Using vision model!")
    else:
        print(f"     [WARNING] Not using vision model. Change to 'MiniMax-Text-01' for image support!")
else:
    print("[ERROR] Property 'vibe4d_model' does NOT exist!")

# 3. Test setting an image path manually
test_image_path = "C:/test_image.png"  # Replace with a real path for testing
print(f"\n[TEST] Setting image path to: {test_image_path}")
bpy.context.scene.vibe4d_chat_image_path = test_image_path
print(f"[TEST] Path after setting: {bpy.context.scene.vibe4d_chat_image_path}")

# 4. Clear it back
print("[TEST] Clearing image path...")
bpy.context.scene.vibe4d_chat_image_path = ""
print(f"[TEST] Path after clearing: '{bpy.context.scene.vibe4d_chat_image_path}'")

print("\n" + "=" * 50)
print("Test complete! Check the results above.")
print("=" * 50)
