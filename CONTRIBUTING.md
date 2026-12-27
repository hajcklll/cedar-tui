# Contributing

Thanks for helping make the little snow fox's winter night even better.

## Development Environment

- Python 3.10+, standard library only — no virtualenv or pip packages needed
- Any ANSI-capable terminal; snapshot mode lets you verify rendering quickly

## Common Commands

```bash
make build     # sync bin/cedar from src/cedar.py
make test      # run the full test suite
make check     # build + test
make package   # build the versioned release archive and checksum
make snapshot  # render one frame to the terminal
```

## Checklist Before Submitting

1. Edit only `src/cedar.py`, then run `make build` to sync `bin/cedar` (tests verify the two are identical).
2. Run `make check` and make sure every test passes.
3. For terminal interaction changes, run `./bin/cedar` manually and confirm cursor, screen and mouse state are restored on exit.
4. Update `README.md` and `CHANGELOG.md` for new features or behaviour changes, and add corresponding tests.

## Commit Messages

Conventional Commits prefixes are recommended: `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`.

## Releases

1. Update `VERSION` in `src/cedar.py` and add the release notes to `CHANGELOG.md`.
2. Run `make package` to sync the executable, run tests, and create the release archive and checksum in `dist/`.
3. Push a version tag matching `VERSION` (for example, `v1.2.0`). GitHub Actions publishes the archive and checksum as a GitHub Release.
