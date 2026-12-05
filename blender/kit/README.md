# Game Character Kit for Blender 5.3 (Windows)

Free tools only. Nothing here touches your Blender until **you** run `install_addons.ps1` and type `yes`.

## Compatibility report (tested 2026‑12‑05 on Blender 5.3.0, headless)

| Tool | Version | Source | Licence | 5.3 result |
|---|---|---|---|---|
| Rigify | built‑in | ships with Blender | GPL | ✅ metarig → generated rig (706 bones) |
| Node Wrangler | built‑in | ships with Blender | GPL | ✅ all `nw_*` operators registered |
| MPFB (MakeHuman) | 2.0.18 | extensions.blender.org | GPL‑3 | ✅ created a base human (19 158 verts), added standard rig (137 bones) |
| Ucupaint | 3.0.2 | extensions.blender.org | GPL‑3 | ✅ quick layer setup on a material |
| ACT: Game Asset Creation Toolset | 2025.2.1 | extensions.blender.org | GPL‑3 | ✅ operators registered |
| EasyWeight | 1.1.3 | extensions.blender.org | GPL‑3 | ✅ panels/pie menus registered (declares 4.2–6.0) |
| Blender MCP add‑on | 2.2 | github.com/ahujasid/blender-mcp | GPL‑3 | ✅ enables; Connect button present. Live link must be checked on your PC |
| Game Character Kit (this kit) | 1.0 | `game_character_kit.py` | GPL‑3 | ✅ check, LODs, weight cleanup, FBX + GLB export |

Notes
* Blender MCP has optional **paid "Premium"** features and optional third‑party generators (Hyper3D, Hunyuan, Tripo, fal…) that need accounts/API keys. The kit does **not** turn any of them on. Telemetry is **off by default** — leave it off.
* All downloads are pinned and checked with SHA‑256 (`addons.json`). A changed file is refused.
* Viewport tools (sculpt brushes, Ucupaint painting, EasyWeight pies) were checked for loading, not hand‑used — the cloud has no screen.

## What's in the kit

| File | Purpose |
|---|---|
| `install_addons.ps1` | downloads + verifies the add‑ons, backs up your Blender settings, asks before installing |
| `game_character_kit.py` | add‑on: **N panel › Game Kit** — project folders, scene settings, Game check, LODs, weight cleanup, export for Unity / Unreal / Godot‑web |
| `verify_setup.py` | prints OK / MISSING for every tool and whether the MCP server is listening |
| `project_template/` | folder layout: refs → blend → sculpt → retopo → textures → rig → anim → export → renders |
| `claude_desktop_config.example.json` | MCP config for the Claude desktop app |
| `addons.json` | pinned versions, URLs, checksums |

## Step by step on Windows

### 1. Get the kit
Download the `blender/kit` folder (or the whole repo as ZIP) and unpack to e.g. `C:\BlenderKit`.

### 2. Check only (changes nothing)
Open **PowerShell** in `C:\BlenderKit` (Shift + right‑click in the folder › *Open PowerShell window here*):
```powershell
powershell -ExecutionPolicy Bypass -File .\install_addons.ps1 -Blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -CheckOnly
```
Use your real path to `blender.exe` (Steam: `C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`).
You should see `OK … sha256 verified` five times.

### 3. Install (asks first, backs up settings)
Close Blender, run the same command **without** `-CheckOnly`, type `yes`.
Backup goes to `%APPDATA%\Blender Foundation\Blender\5.3-backup-<date>`. To undo: close Blender, delete `5.3`, rename the backup to `5.3`.

Prefer clicking? Same result by hand: Blender › Edit › Preferences › Get Extensions › search **MPFB**, **Ucupaint**, **ACT**, **EasyWeight** › Install; Add‑ons › enable **Rigify** and **Node Wrangler**; Add‑ons › ⌄ › *Install from Disk…* › `downloads\blender_mcp_addon.py`.

### 4. Install the kit panel
Blender › Edit › Preferences › Add‑ons › ⌄ › *Install from Disk…* › `game_character_kit.py` › tick it.

### 5. Verify
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python .\verify_setup.py
```
Expect `RESULT: ALL OK`. (MCP shows *not running* here — that's normal in background mode.)

### 6. Connect Claude to your live Blender (MCP)
1. Install **uv** (runs the MCP server). PowerShell:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   Close and reopen PowerShell; `uvx --version` must print a version.
2. Tell Claude where the server is — pick one:
   * **Claude desktop app (chat):** Settings › Developer › Edit Config → paste `claude_desktop_config.example.json` into `claude_desktop_config.json`, save, fully quit and restart Claude.
   * **Claude Code on your PC:** `claude mcp add blender -- uvx blender-mcp`
3. In Blender: press **N** › tab **MCP for Blender** › **Connect to MCP server** (port 9876).
4. Ask Claude: *"Get the Blender scene info."* It should list your objects.

Only one client may connect at a time. The connection is local (`localhost:9876`); nothing is exposed to the internet.

> A **cloud** Claude session (like the one that built this kit) can't reach that local socket. For live control, start a Claude session on your PC (step 6), or share a folder via Claude desktop › Settings › Claude Code › Remote Control so a cloud session can run scripts there.

## Workflow (tools per stage)

| Stage | Tools | Tip |
|---|---|---|
| Base body | **MPFB** › New human, sliders, skin, eyes, clothes | Start from MPFB's low‑poly proxy topology for games |
| Sculpt | Sculpt mode, Multires/Dyntopo, Remesh | Sculpt detail goes to **02_sculpt**, bake it later |
| Retopology | Snap to face + Shrinkwrap, Poly Build, Quad Remesher‑free alternatives: MPFB proxy, **ACT** cleanup | Target 15–30 k tris PC hero, 5–10 k mobile |
| UVs | UV editor, **ACT** (UV tools, texel density), Live Unwrap | 1 map, consistent texel density |
| Textures (PBR) | **Ucupaint** layers, **Node Wrangler** (Ctrl+Shift+T loads a PBR set) | Bake normal/AO from sculpt to **04_textures/baked** |
| Rig | **MPFB** standard/Rigify rig or **Rigify** metarig › Generate | Export only deform bones |
| Weights | **EasyWeight** (pie: Shift+W in weight paint), Game Kit › *Clean weights* | Max 4 influences per vertex |
| Optimize | Game Kit › *Game check*, *Make LODs* | Fix n‑gons, open edges, unapplied scale before export |
| Export | Game Kit › *Export for engine* | Unity/Unreal → FBX, Godot/web/Three.js → GLB |

## Kit test log (cloud, Blender 5.3.0)
```
project folders .......... created
MPFB human + standard rig  19 158 verts, 137 bones, 265 vertex groups
Game check ............... TOTAL 26756 / 30000 tris ok
Clean weights ............ FINISHED
LODs ..................... LOD1 13 378, LOD2 6 688, LOD3 2 672 faces
Export Unity/Unreal ...... 07_export/fbx/TestHero.fbx (4.2 MB)
Export Godot/web ......... 07_export/gltf/TestHero.glb (1.8 MB)
verify_setup.py .......... ALL OK
```
