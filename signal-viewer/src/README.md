> **Navigation:** [MR1 Root](../../README.md) / [signal-viewer](../README.md) / src

# Signal Viewer JavaScript Source

Pure JavaScript client-side implementation: `app.js` (UI controls, canvas rendering, WebSocket connection) and `signal.js` (binary frame decoding and decimation).

## Subdirectories & Navigation

- **Parent Directory:** [.. (signal-viewer)](../README.md)
- *No child subdirectories (leaf directory).*

## Related Subsystems & Cross-References

- [Parent (signal-viewer)](../README.md)
- [Unit Tests](../tests/README.md)
- [MR1 Root](../../README.md)

## Directory File Manifest

| File | Type | Description |
| :--- | :--- | :--- |
| [app.js](app.js) | JavaScript Source | Main UI controller handling WebSocket telemetry, controls, and canvas rendering. |
| [signal.js](signal.js) | JavaScript Source | Decoupled signal processing engine for frame unpacking, decimation, and unit scaling. |

---
*Automated documentation check: This directory and its contents are verified by `tests/test_docs_and_references.py`.*
