# Presentation: RC truck safety stop (2026-12-16)

Eight slides with speaker notes.

| File | What it is |
|---|---|
| `rc-truck-safety-stop.pdf` | The slides. Needs no sign-in or internet. |
| `speaker-notes.pdf` | What to say on each slide, plus answers to likely questions |
| `slides.html`, `img/` | The same slides as one web page (scroll down; speaker notes are in each slide's `<aside>`) |
| `speaker-notes.html` | Source of the notes PDF |
| `claude-slides/project/` | Source files of the Claude Slides version: `deck.json` (order, sections, fonts), `deck.css` (styles), `slides/*.html` (one file per slide, with notes) |

## Present it
Open `rc-truck-safety-stop.pdf`.
- **Preview (Mac):** Shift + Command + F. **Chrome:** three dots at the top right of the PDF, then Present.
- Arrow keys change slides, Esc exits.

## Recreate it in Claude (as slides you can edit)
A Claude presentation is private to the account that made it, so in another account it has to be made
again from these files. Give Claude this folder and paste:

> Recreate this presentation as a Claude Slides artifact, using the files in
> `docs/presentation/claude-slides/project/` unchanged. The three pictures on the "range" slide point to
> the old artifact's uploads, so upload the ones in `docs/presentation/img/` and replace the addresses
> in `slides/range.html` using the table in `docs/presentation/README.md`. Keep the slide order in
> `deck.json` and the speaker notes.

| Address in `slides/range.html` | Picture |
|---|---|
| `/_blob/1919de4117ded364fd241953c89eed64` | `img/5ft.png` |
| `/_blob/ec25bb9517a4a2bfb0231593db0bda4c` | `img/6ft.png` |
| `/_blob/26ed7cef19532d12ad1394260add73e9` | `img/7ft.png` |

## Remake the PDF after editing `slides.html`
Open it in Chrome, print, choose "Save as PDF", and turn on "Background graphics". The page size
(1920 x 1080) is already set in the file. `slides.html` and `claude-slides/` are separate copies, so
make any change in both.

## Where the numbers come from
- 5 / 6 / 7 ft camera checks: `data/range_checks.csv`, 2026-12-16 09:20-09:22
- Reaction times: `reaction_times.py` on `docs/stop_events.jsonl` (2026-12-04)
- Everything else from that day: `docs/PROGRESS.md`
