import os
import soundfile as sf
from indextts.infer_v2 import IndexTTS2
from config import AUDIO_DIR


tts = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_fp16=True, use_cuda_kernel=False, use_deepspeed=False)

# 生成TTS
def generate_tts(name, sentences):

    audio_files = []
    for i, sentence in enumerate(sentences):

        out_path = f"{AUDIO_DIR}/{name}_{i}.wav"
        print(f"正在生成第{i+1}/{len(sentences)}个音频，句子：{sentence}, file_name: {out_path}", end='\n')

        # 调用TTS生成音频
        output_path = tts.infer(
            spk_audio_prompt="input/audios/sample_prompt.wav",
            text=sentence,
            output_path=out_path,
            emo_alpha=0.65,
            use_random=False,
            verbose=False
        )
        
        # 验证音频文件是否生成
        if not os.path.exists(out_path):
            raise ValueError(f"TTS未能生成音频文件: {out_path}")

        audio_files.append(out_path)

    return audio_files