import json, sys, wave, array
import sherpa_onnx
M = sys.argv[1]; OUT = sys.argv[2]; SEGS = json.load(open(sys.argv[3], encoding='utf-8'))
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
    model=f"{M}/ar_JO-kareem-medium.onnx", lexicon="", tokens=f"{M}/tokens.txt", data_dir=f"{M}/espeak-ng-data"), num_threads=2, provider="cpu"))
tts = sherpa_onnx.OfflineTts(cfg)
def gen(text, speed):
    a = tts.generate(text, sid=0, speed=speed); return a.samples, a.sample_rate
def save(path, s, sr):
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(array.array('h', [max(-32768, min(32767, int(x * 32767))) for x in s]).tobytes()); w.close()
SPEED = 1.1; durs = []
for i, sg in enumerate(SEGS):
    s, sr = gen(sg['text'], SPEED); save(f"{OUT}/seg{i+1}.wav", s, sr); durs.append(len(s) / sr); print(i + 1, f"dur={durs[-1]:.2f}s")
json.dump(durs, open(f"{OUT}/durs.json", "w"))
