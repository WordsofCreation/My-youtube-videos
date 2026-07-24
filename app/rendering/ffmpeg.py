from pathlib import Path
import shlex, subprocess, json
class FFmpegRenderer:
    def __init__(self, fps=30): self.fps=fps
    def build_landscape_command(self, project: Path, duration: int, output: Path):
        # Safe generated placeholder render; real clips are composited by future scene filters.
        return ['ffmpeg','-y','-f','lavfi','-i',f'color=c=0x3b2416:s=1920x1080:d={duration}:r={self.fps}','-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(output)]
    def build_short_command(self, project: Path, duration: int, output: Path):
        return ['ffmpeg','-y','-f','lavfi','-i',f'color=c=0x3b2416:s=1080x1920:d={duration}:r={self.fps}','-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(output)]
    def save_command(self, project: Path, name: str, cmd):
        p=project/'renders'/f'{name}.ffmpeg.json'; p.write_text(json.dumps({'argv':cmd,'shell_preview':' '.join(shlex.quote(x) for x in cmd)},indent=2),encoding='utf-8'); return p
    def render(self, cmd): subprocess.run(cmd, check=True)
