READLYAI — FINAL VISUAL FIXES

This update is based on the previously supplied ReadlyAI Visibility Fixed project.

Files changed:
- frontend/app.html: removed decorative 01–04 labels from the Reading Workflow list and cache-busted the stylesheet reference.
- frontend/style.css: added final dark-theme overrides for guided reading cards and progress, unified reading stages, simplified the progress status, and refined the Recent Activity container.
- frontend/login.html: fixed Back to home hover visibility, dark input/focus/autofill contrast, and plain-text status messages.
- frontend/register.html: applied the same authentication fixes.

No backend, database, API route, quiz logic, authentication JavaScript, or summarisation logic was changed.

APPLY:
1. Make a backup of your current project folder.
2. Extract this ZIP.
3. Copy the contents of the extracted ai-reading-tool folder into your existing ai-reading-tool folder, allowing the four frontend files to be replaced.
4. Restart Flask using your existing startup command.
5. Hard-refresh the browser with Ctrl + F5.

The update has been checked for valid HTML parsing, balanced CSS braces, and Python backend syntax. Browser-based interaction testing still needs to be done on your computer.
