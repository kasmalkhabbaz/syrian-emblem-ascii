# Syrian Emblem - ASCII Animation

A cinematic ASCII-art animation of the Syrian emblem: three stars ignite above a
golden eagle that materializes out of converging gold dust, then settles into a
slow breathing pulse with a periodic light sweep.

Rendered in real time with **NumPy** and **Tkinter** (no other dependencies).

![Syrian Emblem ASCII animation](assets/syrian_emblem.gif)

## Download

Just want the script? Grab the single file from the [latest release](https://github.com/kasmalkhabbaz/syrian-emblem-ascii/releases/latest/download/syrian_emblem_ascii.py), then:

```bash
pip install numpy
python syrian_emblem_ascii.py
```n
## Requirements

- Python 3.9+ (with Tkinter, bundled in standard installers)
- NumPy

## Quick start

```bash
git clone https://github.com/kasmalkhabbaz/syrian-emblem-ascii.git
cd syrian-emblem-ascii
pip install -r requirements.txt
python src/syrian_emblem_ascii.py
```

## Controls

| Key | Action |
|-----|--------|
| `r` / `R` | Restart animation from t=0 |
| `Esc` | Close window |

## Timeline

| Time (s) | Phase |
|----------|-------|
| 0.0 - 2.8 | Dust gathers into a swirling vortex |
| 2.8 - 6.1 | Emblem materializes radially from the center |
| 5.4 - 6.6 | The three stars ignite one by one |
| 9.3+ | Settle: breathing pulse, light sweep, shooting sparks |

## Regenerating the GIF

The preview is rendered offscreen (no window needed) with Pillow:

```bash
pip install pillow
python tools/render_gif.py --seconds 12 --fps 8 --font-size 9 --colors 24 --rows 36
```n
## License

Released under the [MIT License](LICENSE).




