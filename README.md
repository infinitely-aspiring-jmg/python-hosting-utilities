# Website hosting utilities

My Python Website hosting utilities.

## MP4 to GIF utility

Convert an MP4 file to GIF with:

```bash
python3 hosting_utilities/mp4_to_gif.py path/to/input.mp4 -o path/to/output.gif
```

Useful options:

```bash
python3 hosting_utilities/mp4_to_gif.py input.mp4 --fps 10 --width 360 --start 2.5 --duration 4
```

Notes:
- Requires `ffmpeg` to be installed and available in your shell `PATH`.
- Use `--overwrite` if the output GIF already exists.
