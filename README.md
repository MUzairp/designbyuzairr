# FORME — Custom Font Studio

A responsive, Apple-inspired custom font storefront built with plain HTML, CSS and JavaScript.

## Files
- `index.html` — page structure and content
- `style.css` — layout, visual design, responsive styles and animations
- `script.js` — filters, mobile navigation and macOS-style inquiry window
- `logo.png` — replace this with your own logo (keep this exact filename)
- `assets/` — place product specimen images or other assets here

## Run locally
Open `index.html` in a browser. For a local development server, open this folder in VS Code and use the Live Server extension.

## Publish with GitHub + Vercel
1. Create a new GitHub repository.
2. Upload all files and folders in this project (not just the ZIP).
3. In Vercel, choose **Add New → Project**, import the repository.
4. Framework Preset: **Other**. Build Command: leave empty. Output Directory: `.`.
5. Deploy. Future pushes to the connected GitHub branch will trigger redeployments.

## Add your logo
Replace the root-level `logo.png` with your own transparent PNG. Keep the filename `logo.png`.

## Important: order form is frontend-only
The form currently validates the fields, checks the optional attachment and shows a demo confirmation. It does **not** email you, upload files, or save inquiries. Browser JavaScript cannot securely send email by itself. Later, connect the form to your Python backend (or a trusted form/email service). Keep email passwords and API keys on the server, never in `script.js`.

The sample typeface names and font specimens are illustrative placeholders. Replace them with your real fonts, licensing details and pricing before using the site commercially.
