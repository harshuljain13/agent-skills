---
name: excalidraw
description: >
  Use this skill whenever Harshul asks to create a diagram, architecture drawing,
  flowchart, system design visual, or any Excalidraw file. Triggers include:
  "draw this", "make a diagram", "excalidraw this", "visualize this",
  "architecture diagram", "flowchart for X", "make an excalidraw", "diagram for X",
  or any request to create a visual representation of a system, process, or concept.
  Produces .excalidraw files with a professional, clean aesthetic.
---

# Excalidraw Diagram Skill

## Style Guide — Non-Negotiable

Every diagram produced by this skill MUST follow these visual standards:

### Fonts
- **Regular text** (labels, descriptions, annotations): `fontFamily: 3` (Comic Sans / Virgil in Excalidraw)
- **Block-level headings** (section titles, group headers, major component names that contain sub-components): `fontFamily: 2` (Lilita One / bold display font in Excalidraw)
- Never use fontFamily 1 (the default hand-drawn font) — it looks amateur

### Font Family Reference
```
fontFamily: 1  → Virgil (hand-drawn) — DO NOT USE
fontFamily: 2  → Helvetica/Lilita (bold, clean) — USE FOR HEADINGS
fontFamily: 3  → Cascadia/Comic Sans (regular) — USE FOR ALL OTHER TEXT
```

### Colors — Beautiful, Not Blinding

Use these palettes exclusively. They are easy on the eyes with good contrast:

**Backgrounds (fill colors for boxes):**
| Purpose | Color | Hex |
|---|---|---|
| Primary/hero block | Soft blue | `#dbeafe` |
| Secondary block | Soft green | `#dcfce7` |
| Accent block | Soft purple | `#f3e8ff` |
| Warning/attention | Soft amber | `#fef3c7` |
| Data/storage | Soft orange | `#ffedd5` |
| Neutral/infrastructure | Soft gray | `#f3f4f6` |
| Success/output | Soft teal | `#ccfbf1` |
| Input/source | Soft rose | `#ffe4e6` |

**Text colors:**
| Purpose | Color | Hex |
|---|---|---|
| Default text | Near-black | `#1e293b` |
| Heading text | Dark slate | `#0f172a` |
| Muted/secondary | Slate | `#64748b` |
| Success label | Dark green | `#166534` |
| Error/warning label | Dark red | `#991b1b` |

**Border color:** Always `#000000` (black) for all shapes. No exceptions.

**Arrow colors:**
| Purpose | Color | Hex |
|---|---|---|
| Primary flow | Black | `#000000` |
| Secondary/optional flow | Dark gray | `#475569` |
| Highlighted/important flow | Blue | `#2563eb` |

### Shape Standards

**Rectangles (all boxes):**
```json
{
  "roundness": { "type": 3, "value": 12 },
  "strokeColor": "#000000",
  "strokeWidth": 2,
  "fillStyle": "solid",
  "roughness": 0,
  "opacity": 100
}
```
- `roughness: 0` — always. No hand-drawn wobble. Clean and professional.
- `roundness.type: 3` with `value: 12` — gives nice rounded corners.
- Never use sharp corners (`roundness: null`).

**Text inside boxes:**
- Always ensure text fits within the box with padding.
- **Minimum box width**: text width + 40px (20px padding each side)
- **Minimum box height**: text height + 30px (15px padding top/bottom)
- Use `textAlign: "center"` and `verticalAlign: "middle"` for contained text.
- If text overflows, MAKE THE BOX BIGGER. Never let text clip.

**Arrows:**
```json
{
  "strokeColor": "#000000",
  "strokeWidth": 2,
  "roughness": 0,
  "endArrowhead": "arrow",
  "startArrowhead": null
}
```

**Group containers (sections with title + sub-elements):**
```json
{
  "roundness": { "type": 3, "value": 16 },
  "strokeColor": "#000000",
  "strokeWidth": 2,
  "fillStyle": "solid",
  "roughness": 0,
  "opacity": 40
}
```
- Outer section boxes get `opacity: 40` so inner elements remain visible.
- Section title text uses `fontFamily: 2` (bold heading font).

---

## Layout Principles

### Spacing
- **Between elements in a row**: minimum 60px gap
- **Between rows**: minimum 80px gap
- **Section padding**: 40px from section border to inner elements
- **Title to first element**: 50px vertical gap

### Flow Direction
- Default: **left to right** for pipelines/data flows
- Use **top to bottom** for hierarchies or layered architectures
- Never mix directions in the same logical group

### Size Consistency
- All boxes at the same logical level should be the same height
- Minimum box size: 140w x 70h
- Standard box size: 180w x 80h
- Large/hero blocks: 260w x 160h

### Visual Hierarchy
1. **Title**: fontSize 28, fontFamily 2, centered at top
2. **Section headings**: fontSize 20, fontFamily 2, top-left of section box
3. **Component labels**: fontSize 16, fontFamily 3, centered in box
4. **Sub-labels/descriptions**: fontSize 13, fontFamily 3, below or inside component
5. **Annotations**: fontSize 12, fontFamily 3, color `#64748b`

---

## Element Structure Template

Every Excalidraw file must follow this JSON structure:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "agent-skills/excalidraw",
  "elements": [...],
  "appState": {
    "gridSize": 20,
    "viewBackgroundColor": "#ffffff"
  },
  "files": {}
}
```

### Element ID Convention
Use descriptive, kebab-case IDs:
- Boxes: `{section}-{name}` (e.g., `current-andes`, `future-dzk-core`)
- Text: `{parent}-text` or `{parent}-heading`
- Arrows: `arrow-{source}-to-{target}`
- Sections: `section-{name}`

### Required Element Fields
Every element must include ALL of these fields:
```json
{
  "id": "unique-id",
  "type": "rectangle|text|arrow|ellipse|line",
  "x": 0,
  "y": 0,
  "width": 100,
  "height": 50,
  "strokeColor": "#000000",
  "backgroundColor": "#dbeafe",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 0,
  "opacity": 100,
  "angle": 0,
  "seed": 1,
  "version": 1,
  "versionNonce": 1,
  "isDeleted": false,
  "boundElements": null,
  "updated": 1,
  "link": null,
  "locked": false,
  "groupIds": [],
  "roundness": { "type": 3, "value": 12 }
}
```

### Text Binding
When text is inside a container (box):
- Container element: `"boundElements": [{"type": "text", "id": "text-element-id"}]`
- Text element: `"containerId": "container-element-id"`
- Text gets `verticalAlign: "middle"` and `textAlign: "center"`

---

## Diagram Types

### Architecture / System Diagram
```
[Title at top, fontSize 28, fontFamily 2]

[Section: Current State]  ← red/amber tinted, opacity 40
  [Box] → [Box] → [Box] → [Box]
  annotation below

[Section: Future State]  ← green/blue tinted, opacity 40
  [Box] → [Box] → [Hero Block] → [Box] → [Consumer 1]
                                        → [Consumer 2]
  annotation below

[Key takeaways / legend at bottom]
```

### Flowchart
```
[Title]
[Start] → [Process] → [Decision Diamond] → [Yes path] → [End]
                                          → [No path] → [Loop back]
```

### Component Diagram
```
[Title]
[Layer 1 - section box]
  [Component A]  [Component B]  [Component C]
[Layer 2 - section box]
  [Component D]  [Component E]
[Layer 3 - section box]
  [Infrastructure]
```

---

## Checklist Before Output

Before writing the final .excalidraw file, verify:

- [ ] All `roughness: 0` (no hand-drawn look)
- [ ] All boxes have `roundness: { "type": 3, "value": 12 }`
- [ ] All borders are `strokeColor: "#000000"`
- [ ] Text fits inside boxes (width check: textLength * fontSize * 0.6 < boxWidth - 40)
- [ ] Headings use `fontFamily: 2`, everything else uses `fontFamily: 3`
- [ ] Colors are from the approved palette only
- [ ] No overlapping elements
- [ ] Arrows don't cross through boxes
- [ ] Consistent spacing between elements
- [ ] Title exists at the top with fontSize 28
- [ ] File saves to requested location or `/Volumes/workplace/excalidraws/` by default

---

## Output

Always save as `.excalidraw` file (JSON format). Tell the user they can open it with:
- Excalidraw VS Code extension
- https://excalidraw.com (paste the JSON)
- Any tool that reads Excalidraw format
