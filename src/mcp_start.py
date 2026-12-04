import bpy, addon_utils
addon_utils.enable("blender_mcp", default_set=True)
assert hasattr(bpy.context.scene,"blendermcp_auto_start_server"), "MCP addon not enabled"
bpy.context.scene.blendermcp_auto_start_server=True
bpy.context.scene.objects[0].name="WaraqaMCPProbe"
