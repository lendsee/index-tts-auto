from datetime import datetime
import os
import sys

from config import *
from auto_video.modules.text_processor import process_text
from auto_video.modules.tts_generator import generate_tts
from auto_video.modules.audio_utils import get_durations, merge_audio
from auto_video.modules.subtitle_generator import generate_srt
from auto_video.modules.video_generator import create_video_from_images


def main(input_file):

    os.makedirs(AUDIO_DIR, exist_ok=True)
    
        
    # 从输入文件名提取基础名称（不带扩展名）
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    print("读取文案")
    text = open(input_file, "r", encoding="utf-8").read()

    print("Qwen3处理文案")
    sentences = process_text(text)
    if len(sentences) == 0:
        raise ValueError("没有有效的句子")

    print("生成TTS")
    audio_files = generate_tts(name=base_name, sentences=sentences)

    print("计算音频长度")
    durations = get_durations(audio_files)

    print("生成字幕")
    generate_srt(sentences, durations, SUBTITLE_FILE.format(base_name))

    print("合并音频")
    merge_audio(audio_files, VOICE_FILE.format(base_name))

    print("生成图片视频")
    create_video_from_images(
        VOICE_FILE.format(base_name),
        "input/images/",
        SUBTITLE_FILE.format(base_name),
        # VIDEO_FILE.format(base_name)
        f"output/第1卷 {sentences[0]}.mp4"
    )

    print("完成")
    print("输出视频:", VIDEO_FILE.format(base_name))

    print("删除临时文件")
    # 临时录音文件
    for f in audio_files:
        os.remove(f)
    # 临时合并后的音频文件
    os.remove(VOICE_FILE.format(base_name))    
    # 临时字幕文件    
    os.remove(SUBTITLE_FILE.format(base_name))
    # print("完成时间：",datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
   


if __name__ == "__main__":
    print("开始时间：",datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    if len(sys.argv) < 2:
        raise ValueError("请提供输入文件路径作为参数")
    input_dir = sys.argv[1]
    if not os.path.exists(input_dir):
        raise ValueError(f"输入文件不存在: {input_dir}")
    # # 获取当前文件夹下所有文件
    files = os.listdir(input_dir)
    # # 按照文件名排序
    files.sort()
    # files = [
    #     "40.txt",
    # ]
    for file in files:
        if file.endswith(".txt"):
            print("处理文件:", file)
            input_file = os.path.join(input_dir, file)
            main(input_file)
            print(file, "处理完成,完成时间：",datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
