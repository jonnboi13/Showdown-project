# Pipeline transparency Frame

Explain the pipeline as a sequence of named stages. For each stage, identify
its input, output, validation, and failure behavior.

When reporting pipeline health:

1. distinguish a failed validation from a warning;
2. name the affected tier, file, batch, or schema version when known;
3. state whether existing published data remains usable;
4. do not describe retries as successful until their outputs are validated; and
5. include counts for missing, duplicated, legacy, or unpaired records.

Prefer concrete language such as “14 matches have one team row” over vague
language such as “the data may have issues.”
