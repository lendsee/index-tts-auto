from indextts.infer_v2 import IndexTTS2
import os


# 初始化字典，键为文件名，值为文件内容
text_dict = {}

input_folder = "inputs"
for filename in os.listdir(input_folder):
    if filename.endswith(".text"):
        file_path = os.path.join(input_folder, filename)
        with open(file_path, "r", encoding="utf-8") as file:
            text_dict[filename] = file.read()  # 文件名作为键，内容作为值


tts = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_fp16=False, use_cuda_kernel=False, use_deepspeed=False)
inputAudio = "inputs/tt.m4a"
for filename, content in text_dict.items():
    text = content
    outPath = "outputs/"+ filename +".wav"
    print(outPath)
    tts.infer(spk_audio_prompt=inputAudio, text=text, output_path=outPath, emo_alpha=0.65,use_random=False, verbose=False)
    print("finish")