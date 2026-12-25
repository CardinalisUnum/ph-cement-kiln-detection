# Security policy

## Report a problem

Use **Security → Report a vulnerability** on this repository. Do not open a public issue for a vulnerability or an exposed credential.

Include the affected file or page, the steps to reproduce it, and the likely impact. This is a one-person project, so please allow a few days for a reply.

## Supported version

Only the latest commit on `main` is maintained.

## Project rules

- No credentials, Earth Engine project IDs, model weights or source PDFs in the repository.
- Satellite access stays off by default in the published notebook.
- Dependencies are installed from a hash-locked file.
- Downloaded model files are checked against a recorded SHA-256 hash before use.

Run the same checks locally with `python -m safeguards.repo_check`.
