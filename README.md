# youtube-upload-kit

Checks a YouTube video's title, description, tags, chapters, thumbnail and subtitles before you upload it.
It runs on your computer, needs no API key and has no dependencies besides Python 3.10 or newer.

## Install

```bash
pip install git+https://github.com/awaisforge/youtube-upload-kit
```

## Check a video

Put the details in a Markdown or JSON file. See [examples/video.md](examples/video.md).

```bash
ytkit check examples/video.md
ytkit check my-videos/          # every video in a folder
ytkit check --json video.json   # for scripts
```

The exit code is 0 when there are no errors, 1 when there are, and 2 when a file cannot be read.

| Part | What is checked |
|---|---|
| Title | 1 to 100 characters, no `<` or `>` |
| Description | 5,000 characters, no `<` or `>` |
| Tags | 500 characters in total, counted the way YouTube does, and no repeats |
| Hashtags | 60 at most in the title and description together |
| Chapters | start at 00:00, at least 3, in order, 10 seconds or longer |
| Thumbnail | PNG or JPEG, 50 MB at most, long side of 640 pixels or more, 16:9 or 9:16 |

A JSON file uses the keys `title`, `description`, `tags` and `thumbnail`. Only the title is required.

## Other commands

```bash
ytkit tags video.md                 # the tags that fit in 500 characters
ytkit chapters examples/clips.csv   # chapters for clips that play one after another
ytkit srt check captions.srt        # overlaps, long lines and subtitles that are too fast
ytkit srt shift captions.srt 1.5    # move subtitles 1.5 seconds later
ytkit srt vtt captions.srt          # convert to WebVTT
ytkit srt text captions.srt         # transcript without timings
```

These print the result, so add `> new-file.srt` to save it.

## Sources for the limits

- [Title, description and tags](https://developers.google.com/youtube/v3/docs/videos)
- [Chapters](https://support.google.com/youtube/answer/9884579)
- [Hashtags](https://support.google.com/youtube/answer/6390658)
- [Thumbnails](https://support.google.com/youtube/answer/72431)

The subtitle limits (2 lines, 42 characters per line, 20 characters per second) are common reading guidelines, not YouTube rules.

## Run the tests

```bash
python -m unittest discover -s ytkit -t .
```

## License

[MIT](LICENSE)
