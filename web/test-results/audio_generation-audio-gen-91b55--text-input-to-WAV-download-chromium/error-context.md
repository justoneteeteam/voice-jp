# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: audio_generation.spec.ts >> audio generation UI flow from text input to WAV download
- Location: tests\e2e\audio_generation.spec.ts:3:1

# Error details

```
Error: page.waitForEvent: Target page, context or browser has been closed
=========================== logs ===========================
waiting for event "download"
============================================================
```

```
Error: browserContext.close: Target page, context or browser has been closed
```