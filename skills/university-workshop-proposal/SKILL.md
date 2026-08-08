---
name: university-workshop-proposal
description: >
  Use this skill whenever Harshul wants to create a proposal for a university guest
  lecture, guest workshop, seminar, or class session — the kind of document sent to a
  professor or department to pitch teaching a session to students. Triggers include:
  "proposal for a guest lecture at <university>", "workshop proposal for <professor>",
  "adapt my talk for students / for a university", "pitch a session to a CS department",
  "guest lecture at NYU/Rutgers/NCSU", "make a proposal I can send to the professor",
  or any request to turn a topic, handbook, or conference talk into a polished,
  submission-ready proposal for an academic audience. Produces a clean LaTeX PDF
  (Libertine/Biolinum, neutral theme) and can log the submission to the CFP tracker via
  the talks-and-proposals skill. Prefer this over talks-and-proposals when the audience
  is university students and the deliverable is a PDF to hand a professor, not a
  conference CFP form.
---

# University Workshop / Guest Lecture Proposal

This skill produces a polished, submission-ready **LaTeX PDF** pitching a guest lecture
or hands-on workshop to a university professor or department. It differs from a
conference CFP in three ways that shape everything below:

1. **The reader is a professor deciding whether to give up a class slot.** The proposal
   must slot cleanly into a course, name what students walk away with, and impose as
   little burden (compute, setup, logistics) on the department as possible.
2. **The audience is students, not senior practitioners.** Lead with what the session
   builds in them (skills, interview readiness, a mental model), and pitch depth as a
   continuous arc from fundamentals to advanced, not a tool tour.
3. **The artifact is a document you hand someone.** Typography and polish matter. A tidy
   two-to-three page PDF that reads like it was made for their department earns trust.

If the same content is also going to a conference, that is the `talks-and-proposals`
skill's job. The two are complementary: this one owns the university PDF; that one owns
the CFP text and the Notion tracker schema.

## Workflow

### 1. Gather the load-bearing inputs

A few decisions change the whole document, so settle them first (ask the user, or infer
from context and state your assumption). The ones that actually matter:

- **Who and where** — professor's name, university, and (if known) course/department.
- **Topic and source material** — usually one of Harshul's handbooks, repos, or an
  existing conference talk to adapt. Get the repo/handbook link and star count.
- **Format and length** — this determines how much fits. Typical options: a 75-minute
  lecture (no lab), a dense 2-hour workshop with one hands-on lab, a 3-hour extended
  workshop with two labs, or a half-day masterclass. When the scope (e.g. fundamentals
  *through* distributed systems) clearly outgrows the slot, say so and confirm before
  drafting.
- **Audience level** — graduate ML-systems specialists, graduate CS with mixed ML
  background (needs a short fundamentals ramp), a research seminar, or an undergrad+grad
  mix. This sets how much ramp-up Part I needs.
- **Hands-on platform** — do NOT default to Google Colab for everything. Colab can't do
  multi-GPU and often isn't allowed. Propose real GPU platforms (Modal for per-student
  serverless GPUs, Lambda Cloud for on-demand multi-GPU demos) with Colab as a fallback
  only. Present this as a considered compute plan.
- **Log to Notion?** — whether to also create/update a submission entry in the CFP
  tracker (see step 5).

Read `references/content-guide.md` for how to turn these into section content, the
recommended narrative arc, and the tone for an academic audience.

### 2. Fill the template

Start from `assets/proposal-template.tex`. It encodes all the hard-won design decisions
(see "Design principles" below) so you should almost never touch the preamble — edit the
`% ==== EDIT THESE ====` macro block at the top and the body sections.

The default section set, in order: title block, **Session at a Glance** (a boxed
summary table), **Why This Session**, **Learning Outcomes**, **Agenda** (tiered parts
with duration tags), **Compute and Hands-On Platform**, **What the Department Provides**,
and **About the Instructor**. Drop or merge sections to fit the format (e.g. a 75-minute
lecture drops the platform/lab sections).

### 3. Build and verify visually

Compile with the bundled script and then actually look at the result — page fit and
typography are the whole point of a PDF deliverable:

```bash
bash scripts/build.sh path/to/proposal.tex        # compiles + renders PNGs
```

The script uses `tectonic` (install once with `brew install tectonic`; it is a single
self-contained engine, no multi-GB MacTeX). It renders each page to a PNG so you can
Read them and confirm the layout. **Always Read the rendered pages** — check that
headings are title case (not all caps), there are no orphaned near-empty final pages,
and nothing overflows. Rendering needs `pdftoppm` (`brew install poppler`).

If the document spills a few lines onto a near-empty last page, tighten it: reduce
`\parskip` and section spacing slightly, trim a wordy sentence or two, and remove
anything redundant (e.g. links already shown in the title block). Aim for a full, tidy
page count rather than a sparse trailing page. Clean up the PNGs when done.

### 4. Deliver

Hand back the `.pdf` (the artifact) and the `.tex` (so the user can tweak or move it to
Overleaf — the template uses only standard packages and compiles there unchanged). Note
the two or three placeholders the user still needs to confirm (usually date and course).

### 5. Log to Notion (if requested)

Reuse the `talks-and-proposals` skill's CFP tracker rather than reinventing it. Create a
**Submissions** entry with `Conference` set to the university, `Type` including
`Guest Lecture` and `Workshop`, and a body that summarizes format, audience, platform,
and next steps. Link it to a reusable CFP draft if one exists. See that skill for the
exact data-source IDs and schema.

## Design principles (baked into the template — keep them)

These come from real iteration on what reads as professional to a professor. The
template already implements them; preserve them unless the user asks otherwise.

- **Typeface:** Linux Libertine serif body with Biolinum sans-serif headings and title.
  This serif-body / sans-headings pairing reads as modern and polished. Avoid the flat
  Computer Modern default and avoid Times unless the user specifically wants an
  ML-conference-paper look.
- **Headings in title case, never all caps / small caps.** All-caps headings read as
  shouty and dated. Section titles are sans bold in normal case with a thin rule under.
- **No em dashes.** Use commas, colons, or parentheses instead. (Hyphens in compound
  words like "memory-bandwidth-bound" are fine.) This is a specific, repeated preference.
- **Restrained neutral palette by default:** charcoal headings/rules (`#222222`) with
  muted slate-blue links (`#35577D`). Offer the school's brand color as an accent option
  (e.g. NYU violet `#57068C`) — it signals "made for you" — but neutral is the safe
  default. Change the accent by editing one color definition.
- **A boxed "Session at a Glance"** near the top lets a busy reader grasp format,
  audience, and department needs in five seconds.
- **Tiered agenda** with `\tier{Introductory}` labels and `\dur{25 min}` duration tags
  makes the arc and time budget legible at a glance.
- **Low department burden, stated explicitly.** "No campus GPUs or cluster required" and
  "instructor covers GPU costs" remove friction from a yes.

## Files

- `assets/proposal-template.tex` — the LaTeX template with the locked-in design; edit the
  top macro block and the body sections.
- `scripts/build.sh` — compile with tectonic and render pages to PNG for visual review.
- `references/content-guide.md` — intake questions, the narrative arc, section-by-section
  content guidance, tone, and platform planning.
