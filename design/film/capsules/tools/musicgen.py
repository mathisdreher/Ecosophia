"""Generate one seed clip of music locally with MusicGen (CPU). Usage: musicgen.py "<prompt>" out.wav [seconds] [seed]"""
import sys, torch, soundfile as sf
from transformers import AutoProcessor, MusicgenForConditionalGeneration
prompt, out = sys.argv[1], sys.argv[2]
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 28
torch.manual_seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1830)
proc = AutoProcessor.from_pretrained("facebook/musicgen-small")
model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
inputs = proc(text=[prompt], padding=True, return_tensors="pt")
with torch.no_grad():
    audio = model.generate(**inputs, do_sample=True, guidance_scale=3.0, max_new_tokens=int(secs * 50))
sr = model.config.audio_encoder.sampling_rate
sf.write(out, audio[0, 0].numpy(), sr)
print("ok", out, sr, audio.shape[-1] / sr)
