## Video post production visuals and animations

To use *Manim*, the simplest command to render in low quality is:

```bash
manim -ql script.py MyScene
```

To render in high quality and auto play the animation after rendering:

```bash
manim -pqh script.py MyScene
```

To render with no background, just add `-t` to the command:

```bash
manim -pqh -t script.py MyScene
```

To not use the cached data just add the `--disable_caching` flag.

> [!IMPORTANT]
> Run the Manim commands form the root folder of the repo so the rendered animations are stored on the media folder.

To use *yt-dlp* to download high quality videos run:

```bash
yt-dlp "<URL>"
```

To prioritize MP4 format without loosing quality run:

```bash
yt-dlp -S res,ext:mp4:m4a "<URL>"
```

To force format convertion to MP4 run:

```bash
yt-dlp -S res,ext:mp4:m4a --recode mp4 "URL"
```

In case just the audio is needed, run:

```bash
yt-dlp -x --audio-format mp3 "<URL>"
```
