---
name: mermaid-beautify
description: >
  Use this skill whenever Harshul provides a raw Mermaid diagram and asks to
  beautify, style, or make it visually appealing. Triggers include:
  "beautify this mermaid", "style this diagram", "make this mermaid pretty",
  "add colors to this mermaid", "prettify mermaid", "make this visually appealing",
  or any request to improve the look of an existing Mermaid diagram.
  Produces styled .mmd files with pastel colors, bold fonts, and clean aesthetics.
---

# Mermaid Diagram Beautify Skill

## Purpose

Take a raw/unstyled Mermaid diagram and transform it into a visually stunning,
professionally styled diagram using Mermaid's theming and styling capabilities.

---

## Style Guide — Non-Negotiable

Every beautified diagram MUST apply these visual standards:

### Theme Configuration

Always include an `init` directive at the top of the diagram:

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'primaryColor': '#dbeafe',
    'primaryTextColor': '#0f172a',
    'primaryBorderColor': '#000000',
    'secondaryColor': '#dcfce7',
    'secondaryTextColor': '#0f172a',
    'secondaryBorderColor': '#000000',
    'tertiaryColor': '#f3e8ff',
    'tertiaryTextColor': '#0f172a',
    'tertiaryBorderColor': '#000000',
    'lineColor': '#000000',
    'textColor': '#1e293b',
    'fontSize': '16px',
    'fontFamily': 'Comic Sans MS, Comic Sans, cursive',
    'nodeBorder': '#000000',
    'nodeTextColor': '#0f172a'
  }
}}%%
```

### Color Palette — Pastel & Beautiful

Use these pastel colors exclusively for node backgrounds:

| Purpose | Color | Hex |
|---|---|---|
| Primary nodes | Soft blue | `#dbeafe` |
| Secondary nodes | Soft green | `#dcfce7` |
| Accent nodes | Soft purple | `#f3e8ff` |
| Warning/decision | Soft amber | `#fef3c7` |
| Data/storage | Soft orange | `#ffedd5` |
| Neutral/infra | Soft gray | `#f3f4f6` |
| Success/output | Soft teal | `#ccfbf1` |
| Input/source | Soft rose | `#ffe4e6` |
| Highlight | Soft lavender | `#e8e0ff` |
| Special | Soft peach | `#fde8e8` |

**Border color:** Always `#000000` (black) with `stroke-width: 2px`. No exceptions.

**Text color:** Always `#0f172a` (near-black) for maximum readability.

**Link/arrow colors:** Always `#000000` (black) with `stroke-width: 2px`.

### Font Rules

- **Font family**: `Comic Sans MS, Comic Sans, cursive` — friendly, approachable look
- **Font weight**: `bold` on all node text — makes labels pop
- **Font size**: `16px` minimum for node labels, `14px` for edge labels

### Node Shapes — Use the Right Shape for Context

| Element Type | Mermaid Shape | Example |
|---|---|---|
| Process/action | Rounded rectangle `([ ])` or `( )` | `A([Process])` |
| Decision | Diamond `{ }` | `B{Decision?}` |
| Data/IO | Parallelogram `[/ /]` | `C[/Data Input/]` |
| Database | Cylinder `[( )]` | `D[(Database)]` |
| Start/End | Stadium `([ ])` | `E([Start])` |
| Sub-process | Double rectangle `[[ ]]` | `F[[Sub-process]]` |

---

## Styling Rules

### classDef Definitions

Always define reusable style classes after the diagram body:

```mermaid
classDef primary fill:#dbeafe,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef secondary fill:#dcfce7,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef accent fill:#f3e8ff,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef warning fill:#fef3c7,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef data fill:#ffedd5,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef neutral fill:#f3f4f6,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef success fill:#ccfbf1,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef input fill:#ffe4e6,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef highlight fill:#e8e0ff,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
classDef decision fill:#fef3c7,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
```

### Class Assignment Strategy

Assign colors based on the node's ROLE in the diagram:

1. **Inputs/sources** → `input` (soft rose)
2. **Core processes** → `primary` (soft blue)
3. **Secondary processes** → `secondary` (soft green)
4. **Decisions/conditionals** → `decision` (soft amber)
5. **Data stores/databases** → `data` (soft orange)
6. **Outputs/results** → `success` (soft teal)
7. **External systems** → `accent` (soft purple)
8. **Infrastructure/utilities** → `neutral` (soft gray)
9. **Highlighted/important** → `highlight` (soft lavender)

### Link Styling

Style links to be bold and clean:

```mermaid
linkStyle default stroke:#000000,stroke-width:2px
```

For specific important links, use a thicker stroke:
```mermaid
linkStyle 0 stroke:#2563eb,stroke-width:3px
```

---

## Diagram Type-Specific Rules

### Flowcharts (graph TD / graph LR)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {...}}}%%
graph TD
    A([Start]) --> B[Process One]
    B --> C{Decision?}
    C -->|Yes| D[Action A]
    C -->|No| E[Action B]
    D --> F([End])
    E --> F

    class A,F input
    class B primary
    class C decision
    class D secondary
    class E accent

    classDef primary fill:#dbeafe,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
    classDef secondary fill:#dcfce7,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
    classDef accent fill:#f3e8ff,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
    classDef decision fill:#fef3c7,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold
    classDef input fill:#ffe4e6,stroke:#000000,stroke-width:2px,color:#0f172a,font-weight:bold

    linkStyle default stroke:#000000,stroke-width:2px
```

### Sequence Diagrams

Use the init block to style participants and messages:

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'actorBkg': '#dbeafe',
    'actorBorder': '#000000',
    'actorTextColor': '#0f172a',
    'actorFontFamily': 'Comic Sans MS, Comic Sans, cursive',
    'actorFontWeight': 'bold',
    'signalColor': '#000000',
    'signalTextColor': '#0f172a',
    'noteBkgColor': '#fef3c7',
    'noteBorderColor': '#000000',
    'noteTextColor': '#0f172a',
    'activationBkgColor': '#dcfce7',
    'activationBorderColor': '#000000',
    'sequenceNumberColor': '#ffffff'
  }
}}%%
```

### Class Diagrams

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'classText': '#0f172a',
    'primaryColor': '#dbeafe',
    'primaryBorderColor': '#000000',
    'primaryTextColor': '#0f172a',
    'lineColor': '#000000'
  }
}}%%
```

### State Diagrams

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'primaryColor': '#dbeafe',
    'primaryBorderColor': '#000000',
    'primaryTextColor': '#0f172a',
    'lineColor': '#000000',
    'transitionColor': '#000000',
    'stateBkg': '#dbeafe',
    'stateLabelColor': '#0f172a'
  }
}}%%
```

### Gantt Charts

```mermaid
%%{init: {
  'theme': 'base',
  'themeVariables': {
    'primaryColor': '#dbeafe',
    'primaryBorderColor': '#000000',
    'taskBkgColor': '#dbeafe',
    'activeTaskBkgColor': '#dcfce7',
    'doneTaskBkgColor': '#ccfbf1',
    'critBkgColor': '#ffe4e6',
    'critBorderColor': '#000000',
    'taskTextColor': '#0f172a',
    'taskTextDarkColor': '#0f172a',
    'sectionBkgColor': '#f3f4f6',
    'gridColor': '#e2e8f0',
    'todayLineColor': '#2563eb'
  }
}}%%
```

---

## Transformation Process

When beautifying a raw Mermaid diagram:

1. **Parse** the diagram type (flowchart, sequence, class, state, gantt, etc.)
2. **Preserve** all logical connections, node names, and labels exactly
3. **Add** the appropriate `%%{init: ...}%%` block at the top
4. **Upgrade** node shapes where appropriate (plain `[]` → rounded `([])` for start/end)
5. **Add** `classDef` definitions with the pastel palette
6. **Assign** classes to nodes based on their semantic role
7. **Add** `linkStyle default` for consistent arrow styling
8. **Improve** edge labels if they are missing or unclear (but never change meaning)
9. **Fix** any syntax issues in the original

### What NOT to Change
- Node IDs
- Logical flow/connections
- Edge labels that carry meaning
- The diagram type (don't convert a flowchart to a sequence diagram)
- Subgraph structure and groupings

---

## Output Format

Output the beautified diagram as a `.mmd` file (Mermaid markdown format).

Default save location: `/Volumes/workplace/mermaid-diagrams/`

If the user doesn't specify a filename, derive one from the diagram's title or purpose.

Tell the user they can render it with:
- Mermaid Live Editor: https://mermaid.live (paste the content)
- VS Code Mermaid extension
- GitHub/GitLab markdown (wrap in ```mermaid code block)
- Any tool that supports Mermaid syntax

---

## Checklist Before Output

Before writing the final `.mmd` file, verify:

- [ ] `%%{init: ...}%%` block is present at the top with correct theme variables
- [ ] Font family is set to `Comic Sans MS, Comic Sans, cursive`
- [ ] All node backgrounds use colors from the approved pastel palette
- [ ] All borders are `stroke:#000000,stroke-width:2px`
- [ ] All text is `color:#0f172a` with `font-weight:bold`
- [ ] `classDef` styles are defined for all used classes
- [ ] Classes are assigned to all nodes
- [ ] `linkStyle default` is set for arrow consistency
- [ ] Original logic/flow is preserved exactly
- [ ] No syntax errors (diagram renders cleanly)
- [ ] Diagram type-specific theming is applied correctly
