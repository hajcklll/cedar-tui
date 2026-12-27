# NO.25 · Cedar — A Pixel Winter Night TUI Game & Screensaver for Linux Terminals

A zero-dependency **Python 3 terminal TUI game & screensaver**, ported and enhanced from the single-file web version `web/NO_25-cedar.html`. It uses TrueColor half-block characters (`▀`) for double vertical pixel density, and features a re-animated, articulated snow fox intro with a four-phase run cycle.

## Project Layout

- `bin/cedar` — ready-to-run executable (synced from `src/cedar.py` by `make build`)
- `src/cedar.py` — full source code (Python standard library only, no pip dependencies)
- `web/NO_25-cedar.html` — original web reference version
- `tests/test_cedar.py` — zero-dependency unittest suite
- `Makefile` — handy dev commands (`build` / `test` / `check` / `snapshot`, etc.)
- `install.sh` — one-step install / uninstall script
- `CHANGELOG.md`, `CONTRIBUTING.md`, `LICENSE` — release notes, contribution guide, MIT license
- `README.md` — this document

## Requirements

- Linux / macOS / Termux
- Python **3.10+** (packaged with Python 3.14.4)
- A UTF-8 terminal with true color (`COLORTERM=truecolor`) or 256 colors; terminals supporting the SGR mouse protocol get hover reticles and drag interactions

## Installation

### Option 1: install script (recommended)

After extracting the archive, enter the directory and run:

```bash
tar -xf cedar-tui.tar
cd cedar-tui
./install.sh
```

The script installs the game to `~/.local/share/cedar/cedar.py` and creates the launcher at `~/.local/bin/cedar`. If `~/.local/bin` is not in your `PATH`, add this line to `~/.bashrc` or `~/.zshrc` and reopen your terminal:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Uninstall:

```bash
./install.sh --uninstall
```

### Option 2: manual install

```bash
mkdir -p ~/.local/bin
cp bin/cedar ~/.local/bin/cedar
chmod +x ~/.local/bin/cedar
```

Or run it straight from the repo without installing:

```bash
./bin/cedar
```

## Command-line Options

| Command | Description |
| --- | --- |
| `cedar` | Start the interactive game (plays the snow fox intro first; press any key to skip) |
| `cedar -s` | Screensaver mode (hides the bottom bar, auto-spins slowly, press any key or click to exit) |
| `cedar -s --clock` | Screensaver mode with a minimal clock and date in the top-right corner |
| `cedar --idle 60` | Enter the screensaver after 60 seconds of inactivity (`0` disables, default `60`) |
| `cedar --demo-fox` | Loop the enhanced snow fox intro animation |
| `cedar --paper` | Start with the warm paper daytime theme |
| `cedar --mode bayer` | Set the texture mode (`pixel` / `bayer` / `wire`) |
| `cedar --no-intro` | Skip the intro animation |
| `cedar --intro` | Also play the intro animation in screensaver mode |
| `cedar --fps 24` | Set the target frame rate (default `24`) |
| `cedar --snapshot 2` | Simulate the given number of seconds, render one frame to stdout and exit (for testing) |
| `cedar --version` | Print the version |
| `cedar --help` | Show all options |

## Controls

### Keyboard

- `←` / `→` (or `a` / `d`): rotate the Christmas tree (with inertia)
- `Space` / `g`: blow a gust of wind and snow (random 4–8 second gust)
- `w`: brush snow off the tree
- `b`: pack a snowball / keep rolling it bigger
- `n`: stack two snowballs into a snowman in a hat (waves and sprays snow to spell `MERRY CHRISTMAS`)
- `[` / `]`: push the last snowman left or right (colliding with another shatters both)
- `f`: pet the snow fox (hops, squints, hearts float up)
- `l`: toggle the lantern on the left
- `x`: pull out / put back the shelf support stick on the right
- `m` / `1`: cycle pixel / woodcut / wireframe texture
- `t` / `2`: toggle ink / paper day–night theme (sun and moon set and rise with a Bayer grain transition)
- `r` / `3`: toggle auto-spin
- `o` / `5`: toggle orbiting lettering (`SILENT NIGHT · NO.25 · 2027`)
- `p` / `6`: toggle horizontal cross-section scanlines
- `c`: toggle the minimal clock in the top-right corner
- `i`: replay the snow fox intro animation
- `s`: enter screensaver mode
- `?`: toggle the key help
- `q` / `Esc`: quit (restores cursor, screen and mouse state)

### Mouse

- Hovering over snowballs, ornaments, snowmen, the support stick or the tilted board shows a white four-corner selection box
- Drag the tree to rotate it; brush over the branches to sweep snow off and leave fading trails
- Drag on the snow to pack a snowball (snow on the ground is conserved; bare ground only rolls it without growing); push it along the ground to grow it, lift and throw it for a parabolic arc
- Drag a snowball onto another, or drop one onto another from above, to merge them into a snowman; hitting the tree makes it jiggle elastically by region; hitting the fox gives it X eyes and a snow shake; rolling one too big bursts it into snow mist
- Click a snowman to make it wave and replay the sky lettering; drag a snowman to move or throw it — dropping from high up shatters it, and two colliding snowmen shatter both
- Drag the 8 ornaments (bauble / prism / ribbon `ribbonL` / bow / bell / snowflake / star / streamer `ribbonR`) onto the tree or back onto the shelf
- Click or pull out the stick on the right to tilt the shelf and slide ornaments off; click the tilted board or the stick on the ground to prop it back up
- Click the easel to change texture, the wind-up key to toggle auto-spin, the mailbox flag to toggle lettering, the star on top to force a 15-second gust, the moon/sun to switch day/night, and the lantern to toggle its glow

## Development & Testing

Only edit `src/cedar.py`, then sync `bin/cedar` with `make build`:

```bash
make build     # sync bin/cedar
make test      # run the full test suite (stdlib only)
make check     # build + test
make snapshot  # render one frame to the terminal
```

The suite covers CLI options, snapshot frames for every theme / texture, `NO_COLOR` fallback, non-TTY fallback, canvas rendering, key interactions, the snowball-to-snowman flow, idle screensaver and the install script — 29 tests in total. CI runs the same suite on Python 3.10 / 3.11 / 3.12 / 3.13.

## License

[MIT](LICENSE)
