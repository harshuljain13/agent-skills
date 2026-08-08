# Content Guide: University Workshop / Guest Lecture Proposals

How to turn a topic and a target into a proposal a professor will say yes to. The
`assets/proposal-template.tex` handles the look; this handles the words.

## Intake: the decisions that change the document

Settle these before drafting. Infer from context where you can and state assumptions;
ask only when a wrong guess would waste real work.

| Input | Why it matters |
|---|---|
| Professor + university (+ course) | Salutation, the "prepared for" line, and how tightly to fit a syllabus. |
| Source material (handbook / repo / talk) | The spine of the content and the credibility anchor. Get the link + star count. |
| Format and length | Governs how much fits. See "Format shapes scope" below. |
| Audience level | Sets how much fundamentals ramp Part I needs. |
| Emphasis | What to foreground: systems + interview readiness, production engineering, research frontier, or career + practical skills. |
| Hands-on platform | Real GPUs vs notebook. See "Platform planning". |

## Format shapes scope

Scope must match the slot. When the topic the user wants (e.g. "fundamentals through
distributed systems, with real hands-on") clearly overflows the slot, flag it and
confirm the structure before drafting rather than cramming.

- **75-minute lecture** — concept + live demo, no student lab. Drop the platform/lab
  sections. Advanced material becomes demo, not exercise.
- **Dense 2-hour workshop** — full arc as lecture/demo with one focused hands-on lab;
  show the advanced/distributed material as a live demo, not a second lab.
- **3-hour extended workshop** — the full arc with two labs (e.g. single-node, then
  distributed).
- **Half-day masterclass (~4h)** — full depth with a break and multiple guided labs.

## The narrative arc

The strongest university proposals build **one continuous mental model** rather than
touring tools. A reliable spine, adapted per topic:

**Foundations (Introductory) → Core mechanism / single-node (Intermediate) → Scale /
distributed / production (Advanced) → Wrap-up.**

For a mixed-background graduate audience, open with a short fundamentals ramp so nobody
is lost before the interesting part. For a research seminar, compress the ramp and
expand the advanced/open-problems section. For undergrads, lean on intuition over
internals.

## Section-by-section

- **Session at a Glance** — a boxed table a busy professor reads in five seconds:
  format, arc, level, prerequisites, hands-on, department needs. Fill values only.
- **Why This Session** — three short paragraphs. (1) The real gap this closes, felt by a
  student entering the field; tie it to something concrete like interviews or first-job
  assignments. (2) What the session builds, framed as a continuous mental model, with
  the hands-on payoff. (3) Credibility: the handbook/repo, prior accepted venues, and how
  the university treatment goes deeper than a conference tour.
- **Learning Outcomes** — concrete, checkable capabilities ("explain X", "deploy and
  benchmark Y"), not "gain understanding of". Include at least one hands-on outcome.
- **Agenda** — tiered parts with `\tier{...}` labels and `\dur{NN min}` tags. Each part:
  a one-line format note, a few bullets, and for interactive parts a checkpoint question
  or a labelled lab block. Make the time budget add up to the slot.
- **Compute and Hands-On Platform** — see below.
- **What the Department Provides** — the minimal ask, and an explicit list of what is
  NOT needed. Low friction is what earns a yes.
- **About the Instructor** — grounded third-person bio: current role + company, one or
  two concrete scale numbers, years of experience, mentoring, the handbook, prior
  accepted venues, and an alum "give back" line where true.

## Platform planning (do not default everything to Colab)

Colab cannot do multi-GPU and is often disallowed, so it is a fallback, not the plan.
Propose real GPUs and present it as a considered compute plan:

- **Primary student lab: Modal** — serverless GPUs each student reaches from a laptop
  with a free account; one command provisions an ephemeral A10G/A100, runs the exercise,
  releases it. No cluster, no shared machine.
- **Advanced demo: Lambda Cloud or a Modal multi-GPU function** — on-demand multi-GPU for
  the distributed/tensor-parallel demonstration, instructor-run.
- **Fallback: Google Colab** — no-setup path for the single-node lab only.

Always minimize department burden: no campus GPUs or cluster; instructor supplies a
starter repo + setup guide 48 hours ahead, a recorded demo as a safety net, and covers
GPU costs.

## Tone and voice

Written by a practitioner, to a professor, for students. Energetic but not salesy.
Ground claims in real systems and numbers. For students, weave in the career and
interview-readiness angle alongside the technical depth. Avoid CFP clichés ("journey",
"explore", "gain insights", "deep dive into the fascinating world of").

## Hard formatting rules (repeated user preferences)

- **No em dashes.** Use commas, colons, or parentheses. Hyphens in compound modifiers are fine.
- **Headings in title case**, never all caps or small caps.
- **Neutral palette by default** (charcoal + slate blue). Offer the school brand color as
  an accent option, but do not assume it.
- **Fit the page count.** A tidy 2-3 pages beats a sparse trailing page. If a few lines
  spill, tighten spacing and trim, and drop anything already shown elsewhere (e.g. links
  duplicated from the title block).

## Reusing across schools

The body is largely school-agnostic. To retarget (Rutgers, NCSU, etc.): swap the
salutation and any alum line, keep the accepted-venues credibility, and dial Part I / the
advanced section up or down for the new audience. Keep one reusable draft and branch per
school.

## Logging to Notion

If the user wants it tracked, use the `talks-and-proposals` skill's CFP tracker: a
Submissions entry with `Conference` = the university, `Type` = `Guest Lecture` +
`Workshop`, and a body covering format, audience, platform, and next steps. That skill
holds the exact data-source IDs and status lifecycle.
