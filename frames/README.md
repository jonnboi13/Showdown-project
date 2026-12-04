# Frames

Frames are reusable context for Cogs and Ops. They explain the domain and the
rules for interpreting results; they do not perform analysis themselves.

The initial Frames in this project are deliberately small:

- `pokemon-analysis.md` defines the domain vocabulary.
- `evidence-policy.md` defines how findings must be reported.
- `user-experience.md` defines how technical results should be explained.
- `pipeline-transparency.md` defines how pipeline health and failures are reported.

When an AI provider is added, an Op should select only the Frames needed for
that request and pass them alongside structured facts from the deterministic
pipeline.
