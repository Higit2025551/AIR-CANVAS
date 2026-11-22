# Contributing to Air Canvas Music

Thanks for your interest! Bug reports, ideas, and pull requests are all welcome.

## Reporting bugs or ideas

Open a [GitHub issue](../../issues) and include:

- What you expected and what happened
- Your Windows version, Python version, and webcam model
- Steps to reproduce, and a screenshot or short clip if possible
- For tracking problems: lighting conditions and where your hand was on screen

## Setting up a development environment

```powershell
git clone https://github.com/<your-username>/air-canvas-music.git
cd air-canvas-music
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

No webcam is needed to work on the drawing code. The rendering can be tested with a
blank frame, and the synthesizer can be exercised on its own.

## Project layout

| File | Responsibility |
|---|---|
| `main.py` | App loop, gesture handling, drawing, playback, layout |
| `tracker.py` | MediaPipe hand landmarks and gesture classification |
| `synth.py` | Instruments and sound effects, generated with NumPy |
| `ui.py` | Text, emoji, translucent panels, icons, cached overlays |

Keep audio logic in `synth.py`, hand logic in `tracker.py`, and drawing helpers in `ui.py`.
Put the app's state and event handling in `main.py`.

## Coding guidelines

- Python 3.11+ with type-friendly, readable code. Small functions beat long ones.
- Keep the per-frame work fast. The target is under 16 ms per frame for rendering.
  Cache anything that does not change every frame, as `ui.OverlayCache` does.
- Don't add generated binaries, model files, virtual environments, or screenshots to git.
  They are excluded by `.gitignore`.
- Keep user-facing settings as named constants at the top of the file they belong to.
- Match the existing style: docstrings for modules and public functions, plain comments
  only where the reasoning isn't obvious.

## Making a change

1. Fork the repository and create a branch from `main`:
   `git checkout -b feature/short-description`
2. Make your change in small, focused commits with clear messages.
3. Test it:
   - Run `python main.py` with a webcam and check the feature by hand.
   - For rendering changes, check the screen at 1280×720 and in both camera and dark-background modes.
   - Confirm that `python -m py_compile main.py tracker.py synth.py ui.py` passes.
4. Update `README.md` if you add a gesture, shortcut, or setting.
5. Open a pull request. Describe what changed, why, and how you tested it.

## Pull request checklist

- [ ] The app starts and runs without errors
- [ ] The change is tested on a real webcam (or the reason it can't be is stated)
- [ ] No unrelated formatting or file changes
- [ ] No secrets, personal paths, or generated files are included
- [ ] README updated if user-facing behavior changed

## Ideas for contributions

- Additional instruments or a scale selector
- A recording mode that exports the song as a WAV file
- Better gesture recognition for left-handed use or different hand sizes
- A macOS or Linux setup guide, tested on those systems
- Translations of the on-screen hints

## Code of conduct

Be kind and constructive. Assume good intent, review the code rather than the person, and
keep discussions focused on making the project better.
