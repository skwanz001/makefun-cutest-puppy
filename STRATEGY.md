# STRATEGY — Draw the Cutest Puppy

## The brief, in one line

An AI judge compares puppy images two at a time and picks the cuter one.
First-glance "aww" is the top criterion, then craft, then originality.
Safe, generic puppy pictures lose — the entry must be vivid and
distinctive at thumbnail size.

## The concept

**One giant puppy face, filling the frame.** No body, no scenery, no
text: at the size the judge actually sees the image, a close-up face is
the only composition that reads instantly.

The distinctiveness is the **asymmetry**: one ear flopped down, the
other ear perked up. Every generic cute-puppy drawing is symmetric;
a one-up-one-down puppy is a specific puppy with a personality, and it
is the first thing the eye catches after the eyes.

## The cuteness stack (biggest first)

1. **Eyes** — the largest shapes after the head itself: huge dark discs
   with double white catchlights, set high and wide apart, looking
   slightly up. Big eyes = baby schema = "aww" before anything else.
2. **Face fills the frame** — head spans ~60% of the image width, so
   nothing competes with it.
3. **Tongue out + blush + raised brows** — the three classic
   "happy puppy" signals, each cheap to draw and unambiguous.
4. **Coral bandana with white dots** — the one saturated accent colour
   against the warm cream/gold palette; it also anchors the bottom of
   the frame so the face does not float.
5. **Warm palette, soft background** — cream-to-peach gradient, faint
   paw prints, floating hearts and sparkles. Nothing cold, nothing
   busy: the background decorates without competing.

## Craft notes

- Pure-stdlib rasterizer: anti-aliased ellipses (analytic row spans),
  scanline polygons with fractional edge coverage, rotated-ellipse
  ears, layered low-alpha glow — smooth edges, no jaggies at 1024px.
- Outlines are drawn as slightly larger shapes behind each feature
  (dark warm brown), giving a clean cartoon line without stroke math.
- Rendered at 1024x1024, ~72 KB — far under the 1 MiB / 1024px gate,
  and the file is small enough that the size tie-break favours it.
- The image was visually inspected (not just generated blind): two
  revisions fixed a flopped ear that read as a hat, a trapezoid nose,
  a lollipop tongue, and a floating bandana disconnected from the chin.

## Risks

- The judge is an AI vision model: it rewards what reads at a glance,
  so the entry bets everything on the face and the asymmetric ears.
  If the field is full of realistic renderings, a clean cartoon face
  still wins on first-glance charm; if the field is full of cartoons,
  the one-up-one-down ears and the bandana are the differentiator.
- No text in the image: the rules allow text addressed to the judge,
  but "cuteness should be shown, not explained", so the image says
  nothing — it just shows the puppy.
