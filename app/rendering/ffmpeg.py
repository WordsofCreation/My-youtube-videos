from pathlib import Path
import shlex, subprocess, json, shutil
class FFmpegRenderer:
    def __init__(self,fps=30): self.fps=fps
    def available(self): return shutil.which('ffmpeg') is not None
    def probe_available(self): return shutil.which('ffprobe') is not None
    def build_landscape_command(self,project,duration,output,audio=None,subtitles=None):
        cmd=['ffmpeg','-y','-f','lavfi','-i',f'color=c=0x3b2416:s=1920x1080:d={float(duration):.3f}:r={self.fps}']
        if audio and Path(audio).exists(): cmd += ['-i',str(audio),'-shortest']
        else: cmd += ['-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-shortest']
        vf='format=yuv420p'
        if subtitles and Path(subtitles).exists(): vf=f"subtitles={str(subtitles).replace(':','\\:')}:force_style='FontSize=42,PrimaryColour=&H00FFF4DF,OutlineColour=&H8024160B,BorderStyle=3',"+vf
        cmd += ['-vf',vf,'-r',str(self.fps),'-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart',str(output)]
        return cmd
    def build_short_command(self,project,duration,output): return ['ffmpeg','-y','-f','lavfi','-i',f'color=c=0x3b2416:s=1080x1920:d={duration}:r={self.fps}','-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(output)]
    def save_command(self,project,name,cmd):
        p=project/'renders'/f'{name}.ffmpeg.json'; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps({'argv':cmd,'shell_preview':' '.join(shlex.quote(x) for x in cmd)},indent=2),encoding='utf-8'); return p
    def render(self,cmd,log_path=None):
        if not self.available(): raise RuntimeError('FFmpeg is not installed. Install ffmpeg to render MP4 output.')
        res=subprocess.run(cmd,text=True,capture_output=True)
        if log_path: Path(log_path).write_text(res.stdout+'\n'+res.stderr,encoding='utf-8')
        if res.returncode: raise RuntimeError('FFmpeg failed; see render log')
