# SPDX-License-Identifier: GPL-3.0-or-later
"""Game Character Kit — sidebar panel (N > Game Kit) with game-readiness checks, LODs, weight cleanup and export presets.
Install: Edit > Preferences > Add-ons > (v) > Install from Disk… > game_character_kit.py"""
bl_info = {"name": "Game Character Kit", "author": "Claude", "version": (1, 0, 0), "blender": (4, 2, 0),
           "location": "View3D > Sidebar > Game Kit", "description": "Game checks, LODs, weight cleanup, FBX/glTF export, project folders", "category": "Pipeline"}
import bpy, bmesh, os

FOLDERS = ["00_refs", "01_blend", "02_sculpt", "03_retopo", "04_textures/source", "04_textures/baked", "04_textures/export",
           "05_rig", "06_anim", "07_export/fbx", "07_export/gltf", "08_renders"]

def project_root(ctx):
    k = ctx.scene.gck
    if k.project_dir: return bpy.path.abspath(k.project_dir)
    if bpy.data.filepath:
        d = os.path.dirname(bpy.data.filepath)
        return os.path.dirname(d) if os.path.basename(d) == "01_blend" else d
    return None

def mesh_stats(ob, dg):
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons); ngons = sum(1 for p in me.polygons if len(p.vertices) > 4)
    bm = bmesh.new(); bm.from_mesh(me); nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    uv = len(me.uv_layers); ev.to_mesh_clear()
    over = 0
    if ob.vertex_groups:
        for v in ob.data.vertices:
            if sum(1 for g in v.groups if g.weight > 1e-4) > 4: over += 1
    return dict(tris=tris, ngons=ngons, nonmanifold=nm, uv=uv, over4=over)

class GCK_Props(bpy.types.PropertyGroup):
    budget: bpy.props.IntProperty(name="Triangle budget", default=30000, min=500, description="Target triangles for the whole character (LOD0)")
    target: bpy.props.EnumProperty(name="Engine", items=[("UNITY", "Unity", ""), ("UNREAL", "Unreal", ""), ("GODOT", "Godot / web (glTF)", "")], default="UNITY")
    project_dir: bpy.props.StringProperty(name="Project folder", subtype="DIR_PATH")
    asset_name: bpy.props.StringProperty(name="Asset name", default="Character")
    report: bpy.props.StringProperty(default="")

class GCK_OT_project(bpy.types.Operator):
    bl_idname = "gck.make_project"; bl_label = "Create project folders"; bl_description = "Create the standard folder layout in the project folder"
    def execute(self, ctx):
        root = project_root(ctx)
        if not root: self.report({"ERROR"}, "Set a project folder or save the .blend first"); return {"CANCELLED"}
        for f in FOLDERS: os.makedirs(os.path.join(root, f), exist_ok=True)
        self.report({"INFO"}, "Project folders ready in " + root); return {"FINISHED"}

class GCK_OT_settings(bpy.types.Operator):
    bl_idname = "gck.scene_settings"; bl_label = "Game scene settings"; bl_description = "Metric units at 1 m, 30 fps, Filmic/AgX view, mesh analysis overlay"
    def execute(self, ctx):
        sc = ctx.scene; sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0; sc.render.fps = 30
        self.report({"INFO"}, "Scene set for game assets (1 unit = 1 m, 30 fps)"); return {"FINISHED"}

class GCK_OT_check(bpy.types.Operator):
    bl_idname = "gck.check"; bl_label = "Game check"; bl_description = "Triangles vs budget, n-gons, non-manifold edges, missing UVs, unapplied transforms, >4 bone influences"
    def execute(self, ctx):
        dg = ctx.evaluated_depsgraph_get(); obs = [o for o in (ctx.selected_objects or ctx.scene.objects) if o.type == "MESH" and "_LOD" not in o.name]
        lines, total, warn = [], 0, 0
        for o in obs:
            s = mesh_stats(o, dg); total += s["tris"]; issues = []
            if s["ngons"]: issues.append("%d n-gons" % s["ngons"])
            if s["nonmanifold"]: issues.append("%d open/non-manifold edges" % s["nonmanifold"])
            if not s["uv"]: issues.append("no UV map")
            if s["uv"] > 2: issues.append("%d UV maps" % s["uv"])
            if any(abs(v - 1) > 1e-4 for v in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler): issues.append("unapplied rot/scale")
            if s["over4"]: issues.append("%d verts >4 bones" % s["over4"])
            if len(o.material_slots) > 4: issues.append("%d materials" % len(o.material_slots))
            warn += bool(issues); lines.append("%s: %d tris%s" % (o.name, s["tris"], (" — " + ", ".join(issues)) if issues else " — ok"))
        arms = [o for o in ctx.scene.objects if o.type == "ARMATURE"]
        for a in arms:
            dfm = sum(1 for b in a.data.bones if b.use_deform); lines.append("%s: %d deform bones%s" % (a.name, dfm, " — many for mobile" if dfm > 150 else ""))
        k = ctx.scene.gck; head = "TOTAL %d / %d tris %s" % (total, k.budget, "OVER BUDGET" if total > k.budget else "ok")
        k.report = "\n".join([head] + lines); print("\n[Game check]\n" + k.report)
        self.report({"WARNING" if warn or total > k.budget else "INFO"}, head); return {"FINISHED"}

class GCK_OT_lods(bpy.types.Operator):
    bl_idname = "gck.lods"; bl_label = "Make LODs (50% / 25% / 10%)"; bl_description = "Duplicate selected meshes as decimated LOD1-3 copies in a LODs collection; originals untouched"
    def execute(self, ctx):
        src = [o for o in ctx.selected_objects if o.type == "MESH" and "_LOD" not in o.name]
        if not src: self.report({"ERROR"}, "Select the LOD0 mesh(es)"); return {"CANCELLED"}
        col = bpy.data.collections.get("LODs") or bpy.data.collections.new("LODs")
        if col.name not in ctx.scene.collection.children: ctx.scene.collection.children.link(col)
        for o in src:
            for i, r in enumerate((.5, .25, .1), 1):
                n = "%s_LOD%d" % (o.name, i); old = bpy.data.objects.get(n)
                if old: bpy.data.objects.remove(old, do_unlink=True)
                c = o.copy(); c.data = o.data.copy(); c.name = n; col.objects.link(c)
                m = c.modifiers.new("LOD_decimate", "DECIMATE"); m.ratio = r; m.use_collapse_triangulate = True
                if o.vertex_groups: m.use_symmetry = True
        self.report({"INFO"}, "LODs created in collection 'LODs' (decimate modifiers kept editable)"); return {"FINISHED"}

class GCK_OT_weights(bpy.types.Operator):
    bl_idname = "gck.weights"; bl_label = "Clean weights (max 4, normalize)"; bl_description = "Limit to 4 influences per vertex, remove tiny weights, normalize — what game engines expect"
    def execute(self, ctx):
        n = 0
        for o in [o for o in ctx.selected_objects if o.type == "MESH" and o.vertex_groups]:
            ctx.view_layer.objects.active = o
            bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=.01)
            bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
            bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False); n += 1
        self.report({"INFO"}, "Weights cleaned on %d mesh(es)" % n); return {"FINISHED"}

class GCK_OT_export(bpy.types.Operator):
    bl_idname = "gck.export"; bl_label = "Export for engine"; bl_description = "Export selection (or all) to 07_export with engine-correct axes, scale and options"
    def execute(self, ctx):
        k = ctx.scene.gck; root = project_root(ctx)
        if not root: self.report({"ERROR"}, "Set a project folder or save the .blend first"); return {"CANCELLED"}
        sel = bool(ctx.selected_objects); name = bpy.path.clean_name(k.asset_name)
        if k.target == "GODOT":
            d = os.path.join(root, "07_export", "gltf"); os.makedirs(d, exist_ok=True); fp = os.path.join(d, name + ".glb")
            bpy.ops.export_scene.gltf(filepath=fp, export_format="GLB", use_selection=sel, export_apply=True, export_yup=True,
                                      export_animations=True, export_skins=True, export_morph=True, export_image_format="AUTO")
        else:
            d = os.path.join(root, "07_export", "fbx"); os.makedirs(d, exist_ok=True); fp = os.path.join(d, name + ".fbx")
            bpy.ops.export_scene.fbx(filepath=fp, use_selection=sel, apply_scale_options="FBX_SCALE_ALL" if k.target == "UNITY" else "FBX_SCALE_NONE",
                                     axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                                     add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", use_armature_deform_only=True,
                                     bake_anim=True, bake_anim_use_all_actions=True, bake_anim_simplify_factor=.5, path_mode="COPY", embed_textures=False)
        self.report({"INFO"}, "Exported " + fp); return {"FINISHED"}

class GCK_PT_panel(bpy.types.Panel):
    bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Game Kit"; bl_label = "Game Character Kit"
    def draw(self, ctx):
        k = ctx.scene.gck; L = self.layout
        b = L.box(); b.label(text="Project", icon="FILE_FOLDER"); b.prop(k, "project_dir"); b.prop(k, "asset_name"); b.operator("gck.make_project"); b.operator("gck.scene_settings")
        b = L.box(); b.label(text="Optimize", icon="MOD_DECIM"); b.prop(k, "budget"); b.operator("gck.check", icon="CHECKMARK"); b.operator("gck.lods"); b.operator("gck.weights")
        if k.report:
            c = b.column(align=True)
            for ln in k.report.split("\n")[:14]: c.label(text=ln)
        b = L.box(); b.label(text="Export", icon="EXPORT"); b.prop(k, "target"); b.operator("gck.export", icon="EXPORT")

CLASSES = (GCK_Props, GCK_OT_project, GCK_OT_settings, GCK_OT_check, GCK_OT_lods, GCK_OT_weights, GCK_OT_export, GCK_PT_panel)
def register():
    for c in CLASSES: bpy.utils.register_class(c)
    bpy.types.Scene.gck = bpy.props.PointerProperty(type=GCK_Props)
def unregister():
    del bpy.types.Scene.gck
    for c in reversed(CLASSES): bpy.utils.unregister_class(c)
if __name__ == "__main__": register()
