"""Read the hook in several local voices: voice_samples.py vi|en OUTDIR VOICE..."""
import pathlib, sys, time
import soundfile as sf
VI = "Dân miền sông nước có một điều kiêng. Đi xuồng ban đêm, đi một mình, mà nghe ai gọi dưới nước thì đừng có thưa. Giọng quen cũng kệ. Cứ im miệng mà chèo."
EN = "There's a rule on the rivers in southern Vietnam. If you're out at night, by yourself, and somebody calls you from the water, you don't answer. It doesn't matter if you know the voice. You keep your mouth shut and you keep rowing."
lang, out, voices = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
out.mkdir(parents=True, exist_ok=True)
if lang == "vi":
    from vieneu import Vieneu
    tts = Vieneu()
    print(tts.list_preset_voices(), flush=True)
    say = lambda v: (tts.infer(VI, voice=v), 48000)
else:
    from kokoro_onnx import Kokoro
    tts = Kokoro("models/kokoro/kokoro-v1.0.onnx", "models/kokoro/voices-v1.0.bin")
    say = lambda v: tts.create(EN, voice=v, speed=0.9, lang="en-us")
for v in voices:
    t = time.time()
    audio, sr = say(v)
    sf.write(out / f"{lang}-{v.replace(' ', '_')}.wav", audio, sr)
    print(f"{v}: {len(audio)/sr:.1f}s audio in {time.time()-t:.1f}s", flush=True)
