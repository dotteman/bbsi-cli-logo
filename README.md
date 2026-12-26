# BBSI CLI logo

Start Codex or Claude Code with a spinning BBSI logo. The letters shrink into a four-row header that stays above the conversation until the CLI exits.

```sh
./start --pinned claude
./start --pinned codex
```

Codex is the default, so `./start --pinned` still works. Put launcher flags before the CLI name and CLI arguments after it. For example, use `./start --pinned codex resume` to resume a Codex session. Use an explicit target if your prompt is the word `claude` or `codex`.

## Try it

Use macOS or Linux with Python 3.9+, Codex or Claude Code on your `PATH`, and a UTF-8 terminal that supports Braille characters, true color, and VT scrolling margins. The launcher uses only the Python standard library.

If you already have this repository, skip the clone and use your existing path in the examples. To install a fresh copy with GitHub CLI, run

```sh
gh repo clone dotteman/bbsi-cli-logo "$HOME/code/bbsi-cli-logo"
```

Preview the animation and docking without starting either CLI. The preview closes automatically.

```sh
"$HOME/code/bbsi-cli-logo/start" --pinned --preview
```

From your project, run one of these commands

```sh
"$HOME/code/bbsi-cli-logo/start" --pinned claude
"$HOME/code/bbsi-cli-logo/start" --pinned codex
```

Using the full path keeps the CLI in your current project. Keep `start`, `mask`, `spin.py`, and `pinned.py` together.

## Pin the logo whenever you type codex or claude

Add either or both functions to `~/.zshrc` for Zsh or `~/.bashrc` for Bash. Replace conflicting aliases and adjust both paths to your checkout.

```sh
codex() {
    if [ "$#" -eq 0 ]; then
        "$HOME/code/bbsi-cli-logo/start" --pinned codex
    else
        command codex "$@"
    fi
}

claude() {
    if [ "$#" -eq 0 ]; then
        "$HOME/code/bbsi-cli-logo/start" --pinned claude
    else
        command claude "$@"
    fi
}
```

Open a new shell in your project and type `claude` or `codex`. The prompt should appear below the logo. Commands with arguments such as `claude --version` and `codex exec` go directly to the installed CLI.

Use `command claude` or `command codex` to bypass the logo once. To undo the change, remove the functions and open a new shell. Keep the original executables on your `PATH` so the launcher can find them.

## How it works

1. **Draw.** `start` reads the blue, cyan, and white regions from `mask`. It packs each 2 × 4 group of pixels into one Unicode Braille character and colors it with ANSI escape sequences.
2. **Animate.** `spin.py` gives the mask depth and shading, rotates it, then reveals the separate BBSI letters. Running `./start` alone shows the letter reveal. `./start --spin` adds the rotation. Both leave the screen to the selected CLI after the animation.
3. **Pin.** `--pinned` includes the spin. `pinned.py` shrinks the final frame into rows 1–4 and runs the CLI in a pseudo-terminal sized for row 5 downward. It adjusts scrolling margins and intercepts screen clears and screen switches so the CLI can redraw below the logo. The wrapper stays active until the CLI exits.

## If the header is missing

Start with at least **42 columns × 13 rows**. If the window is too small at launch, input or output is redirected, or `TERM=dumb`, the launcher skips the animation and starts the CLI directly. Enlarge the window and relaunch. During a pinned session, the wrapper hides the header when space runs out and redraws it when space returns.

If the preview works but scrolling overwrites the logo, try a terminal with VT origin mode and scrolling margin support. Use `command claude` or `command codex` for a session without the wrapper.
