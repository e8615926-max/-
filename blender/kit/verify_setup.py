"""Check the game-character kit inside Blender. Run in the Scripting tab, or:
   blender --background --python verify_setup.py
Prints one line per tool: OK / MISSING / ERROR, plus whether the MCP server is listening."""
import bpy, addon_utils, socket, json
CHECKS = [("Rigify", "rigify"), ("Node Wrangler", "node_wrangler"), ("FBX export", "io_scene_fbx"), ("glTF export", "io_scene_gltf2"),
          ("MPFB", "bl_ext.user_default.mpfb"), ("Ucupaint", "bl_ext.user_default.ucupaint"),
          ("ACT", "bl_ext.user_default.act_game_asset_creation_toolset"), ("EasyWeight", "bl_ext.user_default.easyweight"),
          ("Blender MCP", "blender_mcp_addon")]
def run():
    rows, ok = [], True
    for label, mod in CHECKS:
        loaded, enabled = addon_utils.check(mod)
        if not enabled:  # extension may live in another repo (e.g. 'blender_org')
            alt = [m.__name__ for m in addon_utils.modules() if m.__name__.endswith('.' + mod.split('.')[-1])]
            for a in alt:
                if addon_utils.check(a)[1]: mod, enabled = a, True; break
        rows.append((label, "OK" if enabled else "MISSING", mod)); ok &= enabled
    s = socket.socket(); s.settimeout(.5)
    try: s.connect(("127.0.0.1", 9876)); mcp = "listening on 9876"
    except OSError: mcp = "not running (in Blender: N panel > 'MCP for Blender' tab > Connect to MCP server)"
    finally: s.close()
    print("\n=== Game-character kit check — Blender %s ===" % bpy.app.version_string)
    for r in rows: print("  %-14s %-8s %s" % r)
    print("  MCP server     %s" % mcp)
    print("RESULT:", "ALL OK" if ok else "SOMETHING MISSING")
    return ok
if __name__ == "__main__": run()
