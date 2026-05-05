def generate_highlights(video_path):
    import numpy as np
    from moviepy.editor import VideoFileClip, concatenate_videoclips

    VIDEO_PATH = video_path
    MAX_TOTAL_DURATION = 700
    CLIP_PRE = 20
    CLIP_POST = 10
    STEP = 0.2

    clip = VideoFileClip(VIDEO_PATH)

    def get_volume(t):
        return np.sqrt(np.mean(
            clip.audio.subclip(t, min(t + STEP, clip.duration))
            .to_soundarray(fps=22000) ** 2
        ))

    times = np.arange(0, clip.duration - STEP, STEP)
    volumes = np.array([get_volume(t) for t in times])

    window = 15
    smoothed = np.convolve(volumes, np.ones(window)/window, mode='valid')

    threshold = np.mean(smoothed) + 1.3 * np.std(smoothed)
    peaks = np.where(smoothed > threshold)[0]

    clusters = []
    current = []

    for p in peaks:
        if not current:
            current = [p]
        elif p - current[-1] < 50:
            current.append(p)
        else:
            clusters.append(current)
            current = [p]

    if current:
        clusters.append(current)

    segments = []

    for c in clusters:
        center_idx = c[np.argmax(smoothed[c])]
        t = times[center_idx]
        start = max(0, t - CLIP_PRE)
        end = min(clip.duration, t + CLIP_POST)
        score = np.max(smoothed[c]) * (end - start)
        segments.append({"start": start, "end": end, "score": score})

    segments = sorted(segments, key=lambda x: x["start"])

    cleaned = []
    for seg in segments:
        if not cleaned:
            cleaned.append(seg)
        elif seg["start"] >= cleaned[-1]["end"]:
            cleaned.append(seg)

    segments = sorted(cleaned, key=lambda x: x["score"], reverse=True)

    selected = []
    total = 0

    for seg in segments:
        duration = seg["end"] - seg["start"]

        if total + duration <= MAX_TOTAL_DURATION:
            selected.append(seg)
            total += duration

    clips = [clip.subclip(s["start"], s["end"]) for s in selected]

    final = concatenate_videoclips(clips, method="compose")

    output_path = "output.mp4"
    final.write_videofile(output_path, fps=30, codec="libx264", bitrate="6000k")

    return output_path