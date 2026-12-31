---
name: ocr-terminal-test-assertions
description: Use when writing or changing GUI integration tests in apps/ai-gaming-agent-mcp that type a terminal command and verify its output with OCR, so the typed command cannot satisfy the assertion.
---

# OCR assertions for terminal output

A screenshot shows the typed command as well as its output. A substring check such as `expected in ocr_text` after `echo "<expected>"` can pass when the command was typed but never ran.

## Procedure

1. Use a fixed phrase of ordinary words (for example `maple grove`). Avoid random hex IDs and underscores, and do not fall back to matching only part of the expected text.
2. Split one word with shell syntax so the typed command does not contain the phrase, even if the prompt wraps:
   - Linux and macOS: `echo maple gro"ve"`
   - Windows (`cmd.exe` caret escape): `echo maple gro^ve`
3. Require the phrase as a whole OCR line, after normalizing case and whitespace:

```python
output_lines = [" ".join(line.lower().split()) for line in ocr_text.splitlines()]
assert expected_text in output_lines, f"Expected output line {expected_text!r}, got {ocr_text!r}"
```

   Use a lowercase, whitespace-normalized `expected_text`, such as `maple grove`. For example, OCR containing only `$ echo maple gro"ve"` is rejected, while `$ echo maple gro"ve"\nMAPLE   GROVE` is accepted because its second line normalizes to the expected phrase. OCR errors can still alter characters, so inspect failures rather than weakening the assertion.

4. Apply the same pattern to both typed and paste input (`type_text(..., use_paste=True)`).
5. Keep the description of the end-to-end test in the root `README.md` in step with the test.
