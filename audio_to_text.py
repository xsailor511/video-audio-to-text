import whisper_timestamped as whisper
import torch

audio = whisper.load_audio("F:\\TikTokDownload\\Download\\audio_output\\1.wav")

model = whisper.load_model("E:\\HuggingFace\\models\\openai\\whisper-large-v3\\pytorch_model.bin", device=torch.device("cuda:0"))

result = whisper.transcribe(model, audio, language="zh")


import json
print(json.dumps(result, indent = 2, ensure_ascii = False))

# 将result保存为json文件，文件名是result.json
with open("result.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent = 2, ensure_ascii = False)