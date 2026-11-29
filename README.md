<p align="center">
  <img src="press/banners/hero.jpg" alt="msh2classA - Class-A NURBS from 3D scans and AI meshes" width="100%">
</p>

<p align="center">
  <a href="https://github.com/3dpartdesign/msh2classA/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/3dpartdesign/msh2classA?include_prereleases&style=for-the-badge&label=release&labelColor=111418&color=1f8f99"></a>
  <a href="https://github.com/3dpartdesign/msh2classA/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/3dpartdesign/msh2classA/total?style=for-the-badge&labelColor=111418&color=1f8f99"></a>
  <a href="LICENSE"><img alt="License GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-1f8f99?style=for-the-badge&labelColor=111418"></a>
  <img alt="Price: free" src="https://img.shields.io/badge/price-free-1f8f99?style=for-the-badge&labelColor=111418">
</p>

<p align="center">
  <img alt="Rhino 8 / 9" src="https://img.shields.io/badge/Rhino-8%20%2F%209-d8dde2?style=flat-square&labelColor=111418">
  <img alt="Blender 4.2+ experimental" src="https://img.shields.io/badge/Blender-4.2%2B%20%C2%B7%20experimental-d8dde2?style=flat-square&labelColor=111418">
  <img alt="FreeCAD experimental" src="https://img.shields.io/badge/FreeCAD-experimental-d8dde2?style=flat-square&labelColor=111418">
</p>

<h3 align="center">3D scans and AI-generated meshes → Class-A NURBS surfaces.</h3>

<p align="center">
  NURBS patches that look good, are G0 / G1 / G2 with no effort, and take as few clicks as possible.
</p>

<p align="center">
  <a href="#-download"><b>Download</b></a> ·
  <a href="#-watch-it-work"><b>Video</b></a> ·
  <a href="#-what-it-does"><b>Features</b></a> ·
  <a href="#-quick-start-rhino"><b>Quick start</b></a> ·
  <a href="press/README.md"><b>Press kit</b></a> ·
  <a href="https://github.com/3dpartdesign/msh2classA/issues"><b>Report a bug</b></a>
</p>

---

msh2classA builds clean **single-span NURBS patches** on a scan/mesh, patch after patch, with **G0 / G1 / G2**
continuity between them. Few control points, an even CV layout, surfaces that stay easy to edit later. Made for
**automotive reverse engineering**, **industrial design** and turning **AI meshes into real CAD**.

Free and open source, by [3dPARTdesign](https://3dPARTdesign.com) (Marcin Bartoszewski).

## ▶ Watch it work

<p align="center">
  <a href="https://youtu.be/V8qmqVByMQk"><img src="press/banners/video.jpg" alt="Watch the msh2classA demo on YouTube" width="85%"></a>
</p>
<p align="center"><sub>Recorded on an earlier version: a few buttons have new names and some things work better now.</sub></p>

## ⬇ Download

| | Version | Status | File |
|:---:|---|---|---|
| <img src="press/logo/png/msh2classA-rhino-panel.png" width="150" alt="msh2classA for rhino"> | **Rhinoceros** 8 / 9 | alpha, in daily use | `msh2classA-rhino-<version>.zip` |
| <img src="press/logo/png/msh2classA-blender-panel.png" width="150" alt="msh2classA for blender"> | **Blender** 4.2+ | ⚠️ experimental, not tested yet - [blender/README.md](blender/README.md) | `msh2classA-blender-<version>.zip` |
| <img src="press/logo/png/msh2classA-freecad-panel.png" width="150" alt="msh2classA for freecad"> | **FreeCAD** | ⚠️ experimental, not tested yet - [freecad/README.md](freecad/README.md) | `msh2classA-freecad-<version>.zip` |

<p align="center">
  <a href="https://github.com/3dpartdesign/msh2classA/releases"><img alt="Get the latest release" src="https://img.shields.io/badge/%E2%AC%87%20%20get%20the%20latest%20release-1f8f99?style=for-the-badge"></a>
</p>

## ✦ What it does

<table>
<tr>
<td width="50%" valign="top">

### Patches
- **Four clicks, one patch.** Click four corners on the scan/mesh and get a single-span patch fitted to it,
  G0 / G1 / G2 to its neighbours.
- **You choose the continuity:** for every side (SrfContN) and for every corner along a neighbour's edge
  (EdgContUV) - G0, G1 or G2.
- **One-click CV cleanup:** smooth, even out, straighten or relax a patch while its neighbours keep their
  continuity.
- **Over holes in the scan/mesh:** draw 2 or 3 sides, the rest is made like Sweep1.

</td>
<td width="50%" valign="top">

### Surfaces
- **Symmetry:** a mirror plane, mirrored patches, patches cut at the plane.
- **Fillets with no trims**, N-sided patches.
- **RestoreAllUVN:** put the seams of many patches back to G0 / G1 / G2 in one go.
- **Rebuild:** a heavy 20x20 CV or rational surface becomes one clean 6x6 CV patch that takes part.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Scan/mesh tools
- Load, centre on the symmetry plane, put on the floor.
- True size from one measured curve (AI and photogrammetry meshes).
- Align, also with scaling, and auto-align many scans at once.
- Named setups; photos as guides (front / side / rear). Done in any order without losing the centre.

</td>
<td width="50%" valign="top">

### Your data stays yours
- **The customer's scan files are never touched** - in every version.
- Meshes are linked references, not imported into your file.
- Their positions are kept in `scan_setups.json` next to the scans - **the same file for Rhino, Blender and
  FreeCAD**: work in Rhino, go on in Blender or FreeCAD, the scans stay where they were.

</td>
</tr>
</table>

## ⚡ Quick start (Rhino)

1. Download `msh2classA-rhino-<version>.zip` from [Releases](https://github.com/3dpartdesign/msh2classA/releases)
   and unzip it. Keep the files together: the script looks for the `.ini` display mode and the matcap image next
   to itself.
2. In Rhino type `_-RunPythonScript` and choose `msh2classA.py`.
3. Load your scan/mesh and click four corners. The `Help` option explains everything else.

**Which surfaces take part:** every *visible* surface near the scan/mesh, on any layer except the scan/mesh and
photo layers (new patches go to the current layer; if that is a scan/mesh or photo layer, to
`Patches- Msh2classA`). Single-span surfaces with up to 8x8 CV take part fully, also ones not made by
msh2classA: a neighbour's buttons may move their CVs. Trimmed, multi-span or rational ones (e.g. 20x20 CV) are
never changed: only their edges are matched, so a bad edge gives a bad seam. The `Rebuild` button on such a
surface turns an untrimmed one into a clean 6x6 CV patch that takes part. To keep surfaces out, hide their layer
before you start; lock it to use only their edges. The start of every run lists what takes part.

## 🐞 Found a bug? Have an idea?

Open an [issue](https://github.com/3dpartdesign/msh2classA/issues) - a screenshot and the lines from the Rhino
command line help a lot. Or write to **info@3dPARTdesign.com**.

## 🛠 CAD services

<table>
<tr>
<td width="140" align="center"><a href="https://3dPARTdesign.com"><img src="press/logo/png/msh2classA-icon-1024.png" width="110" alt="3dPARTdesign"></a></td>
<td>

Too much work and not enough time? Shapes that won't come out the way you planned them? Trouble with a scan, or a
file to prepare for series production?<br>
**On-demand 3D modeling for production:** custom body kits, NURBS / SubD surfacing, 3D scan cleanup and production
preparation.<br>
**info@3dPARTdesign.com** · [3dPARTdesign.com](https://3dPARTdesign.com)

</td>
</tr>
</table>

## For developers

<details>
<summary><b>Repository layout and build</b></summary>

```
core/      shared, no host program needed (pure Python):
             the math of the Rhino version - B-splines, least squares,
             G0/G1/G2 fitting, smoothing, fillets, N-sided patches
             + builder.py (a patch from 4 corners), setups.py (scan_setups.json),
               meshio.py (STL/OBJ/PLY reader), meshgrid.py (mesh queries),
               iges.py (IGES export), legal.py
rhino/     the Rhino version: fragments of one script, NOT runnable on their own
blender/   the Blender extension (experimental)
freecad/   the FreeCAD workbench (experimental)
assets/    matcap image
press/     logos, banners and the press kit (not part of the program)
tools/     build.py - builds all three versions
tests/     test bench for the Rhino scan/mesh tools (a fake Rhino), see tests/README.md
```

Build everything (Python 3):

```
python tools/build.py
```

`dist/` then holds the Rhino script with its files and the three zips for a release. The order of the Rhino parts
is in `build_order.txt`. Code rules: [DEVNOTES.md](DEVNOTES.md). What changed: [CHANGES.md](CHANGES.md).

</details>

## License

GPL-3.0 with additional terms (GPL-3.0 section 7): see [LICENSE](LICENSE) and [NOTICE](NOTICE). The names
"msh2classA" and "3dPARTdesign" are not licensed for modified versions. Every copy must keep the NOTICE file and
the line the program prints at start. The logos and banners in [press/](press/README.md) are not under the GPL:
see [press/README.md](press/README.md).

<sub>Logo font: [Space Grotesk](https://github.com/floriankarsten/space-grotesk) by Florian Karsten (SIL Open Font
License 1.1). Rhinoceros® is a registered trademark of Robert McNeel & Associates, Blender® of the Blender
Foundation; msh2classA is an independent project, not endorsed by them.</sub>

<p align="center"><img src="press/logo/png/msh2classA-mark-black.png#gh-light-mode-only" width="70"><img src="press/logo/png/msh2classA-mark-white.png#gh-dark-mode-only" width="70"></p>
