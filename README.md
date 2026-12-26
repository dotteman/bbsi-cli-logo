# BBSI CLI logo

Run `./start --pinned` to spin the BBSI logo, reveal the letters, and shrink them into a four-row header. Codex starts underneath. The header stays at the top while the conversation scrolls and disappears when you exit Codex.

## Try it

Use macOS or Linux with Python 3.9+, the Codex CLI on your `PATH`, and a UTF-8 terminal that supports Braille characters, true color, and VT scrolling margins. The launcher uses only the Python standard library.

If you already have this repository, skip the clone and use your existing path in the examples. To install a fresh copy with GitHub CLI, run

```sh
gh repo clone dotteman/bbsi-cli-logo "$HOME/code/bbsi-cli-logo"
```

Preview the animation and docking without starting Codex. The preview closes automatically.

```sh
"$HOME/code/bbsi-cli-logo/start" --pinned --preview
```

From the project you want Codex to work in, run

```sh
"$HOME/code/bbsi-cli-logo/start" --pinned
```

Using the full path keeps Codex in your current project. Keep `start`, `mask`, `spin.py`, and `pinned.py` together.

## Pin the logo whenever you type codex

Add this function to `~/.zshrc` for Zsh or `~/.bashrc` for Bash. Replace any existing `codex` alias and adjust the path to your checkout. For a checkout in `~/code/codex-brand`, use `"$HOME/code/codex-brand/start"`.

```sh
codex() {
    if [ "$#" -eq 0 ]; then
        "$HOME/code/bbsi-cli-logo/start" --pinned
    else
        command codex "$@"
    fi
}
```

Open a new shell in your project and type `codex`. After the animation, the prompt should appear below the logo. Scroll through a conversation to check that the header stays put.

- Plain `codex` uses the pinned launcher.
- Commands with arguments, including `codex --version` and `codex exec`, go directly to the installed CLI. To pin a resumed session, run `"$HOME/code/bbsi-cli-logo/start" --pinned resume`.
- Use `command codex` to bypass the function once. To undo the change, remove the function and open a new shell.

Keep the real `codex` executable on your `PATH`. The launcher looks it up by name, so replacing that executable with the launcher would cause a loop.

## How it works

1. **Draw.** `start` reads the blue, cyan, and white regions from `mask`. It packs each 2 × 4 group of pixels into one Unicode Braille character and colors it with ANSI escape sequences.
2. **Animate.** `spin.py` gives the mask depth and shading, rotates it, then reveals the separate BBSI letters. Running `./start` alone shows the letter reveal. `./start --spin` adds the rotation. Both leave the screen to Codex after the animation.
3. **Pin.** `--pinned` includes the spin. `pinned.py` shrinks the final frame into rows 1–4 and runs Codex in a pseudo-terminal sized for row 5 downward. It adjusts scrolling margins and intercepts screen clears and screen switches so Codex can redraw below the logo. The wrapper stays active until Codex exits.

## If the header is missing

Start with at least **42 columns × 13 rows**. If the window is too small at launch, input or output is redirected, or `TERM=dumb`, the launcher skips the animation and starts Codex directly. Enlarge the window and relaunch. During a pinned session, the wrapper hides the header when space runs out and redraws it when space returns.

If the preview works but scrolling overwrites the logo, try a terminal with VT origin mode and scrolling margin support. Use `command codex` for a session without the wrapper.
