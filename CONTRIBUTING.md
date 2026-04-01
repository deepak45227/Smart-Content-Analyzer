# Contributing

Thank you for contributing to this project.

## Setup

1. Create a virtual environment.
2. Install dependencies from `requirements.txt`.
3. Create `.env` from `.env.example`.
4. Run the app with:

```powershell
uvicorn main:app --reload
```

## Pull Request Guidelines

1. Keep changes focused and small.
2. Write clear commit messages.
3. Update `README.md` when behavior/config changes.
4. Do not commit secrets (`.env`, API keys, passwords).

## Coding Notes

- Prefer async-safe code paths.
- Keep API responses backward-compatible when possible.
- Add helpful comments only where logic is non-obvious.

