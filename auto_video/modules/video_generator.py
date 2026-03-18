import os
import random
from moviepy import (
    AudioFileClip,
    ImageClip,
    CompositeVideoClip,
    TextClip
)
from moviepy.video.fx import FadeIn, FadeOut
from moviepy.video.tools.subtitles import file_to_subtitles

# ----------------------------
# Ken Burns 缩放 + 平移效果
# ----------------------------
def ken_burns_effect(clip, duration, video_size):
    # zoom = 1.06  # 轻微放大，避免边缘露出
    # return clip.resized(lambda t: zoom + 0.02 * (t / duration)).with_position("center")
    vw, vh = video_size

    # 放大比例
    zoom = random.uniform(1.3, 1.6)

    clip = clip.resized(zoom)

    max_x = clip.w - vw
    max_y = clip.h - vh

    # 随机起点和终点
    start_x = random.uniform(0, max_x)
    start_y = random.uniform(0, max_y)

    end_x = random.uniform(0, max_x)
    end_y = random.uniform(0, max_y)

    def crop_func(get_frame, t):

        progress = t / duration

        x = start_x + (end_x - start_x) * progress
        y = start_y + (end_y - start_y) * progress

        frame = get_frame(t)

        return frame[
            int(y):int(y + vh),
            int(x):int(x + vw)
        ]

    return clip.transform(crop_func)

# ----------------------------
# 强制铺满屏幕（无黑边）
# ----------------------------
def make_fullscreen_clip(img_path, video_size, duration):
    w, h = video_size

    clip = ImageClip(img_path).with_duration(duration)

    # 先按高度缩放（保证覆盖）
    clip = clip.resized(height=h)

    # 如果宽度不足，再按宽度缩放
    if clip.w < w:
        clip = clip.resized(width=w)

    # 居中裁剪
    clip = clip.cropped(
        x_center=clip.w / 2,
        y_center=clip.h / 2,
        width=w,
        height=h
    )

    return clip

# ----------------------------
# 创建单张图片 clip（Ken Burns + 淡入淡出）
# ----------------------------
def make_image_clip(img_path, video_size, duration):
    # clip = make_fullscreen_clip(img_path, video_size, duration)
    # clip = ken_burns_effect(clip, duration)
    # clip = clip.with_effects([FadeIn(0.3), FadeOut(0.3)])
    # return clip
    clip = ImageClip(img_path).with_duration(duration)

    clip = ken_burns_effect(clip, duration, video_size)

    clip = clip.with_effects([
        FadeIn(1),
        FadeOut(1)
    ])

    return clip

# ----------------------------
# 根据音频长度循环生成视频片段
# ----------------------------
def create_video_clips(images, video_size, duration_per_image, audio_duration):
    clips = []
    t = 0
    i = 0

    while t < audio_duration:

        duration = random.uniform(
            duration_per_image * 0.7,
            duration_per_image * 1.4
        )

        img = images[i % len(images)]

        clip = make_image_clip(img, video_size, duration)

        clip = clip.with_start(t)

        clips.append(clip)

        t += duration - 1   # 1秒淡入淡出重叠

        i += 1

    return clips

# ----------------------------
# 主函数
# ----------------------------
def create_video_from_images(audio_path, image_dir, subtitle_path, output_file,
                             video_size=(1920, 1080), duration_per_image=10,
                             font_name="/System/Library/Fonts/STHeiti Medium.ttc"):

    # 加载音频
    audio = AudioFileClip(audio_path)
    audio_duration = audio.duration

    # 获取图片列表并随机排序
    images = [os.path.join(image_dir,i) for i in os.listdir(image_dir)
              if i.lower().endswith(("jpg","jpeg","png"))]
    random.shuffle(images)

    # 生成循环片段
    clips = create_video_clips(images, video_size, duration_per_image, audio_duration)


    video = CompositeVideoClip(clips, size=video_size)
    # 添加音频
    video = video.with_audio(audio)
    # 裁剪到音频长度
    video = video.with_duration(audio_duration)

   
    # 使用全局字幕生成器
    # 手动创建字幕剪辑（兼容不同格式）
    subtitles = file_to_subtitles(subtitle_path, encoding="utf-8")
    subtitle_clips = []
    for sub in subtitles:
        if len(sub) == 3:
            start, end, text = sub
        elif len(sub) == 2:  # 处理只有时间和文本的情况
            (start, end), text = sub
        else:
            print(f"跳过格式不正确的字幕行: {sub}")
            continue

        bottom_position = video_size[1] * 0.9
        txt_clip = TextClip(
            font=font_name,
            text=text,
            font_size=60,
            color='white',
            stroke_color='black',
            stroke_width=3,
            method='caption',
            size=(int(video_size[0]*0.8), None)
        ).with_start(start).with_end(end).with_position(('center',bottom_position))
        subtitle_clips.append(txt_clip)
    # 合成最终视频（包含所有字幕剪辑）
    final = CompositeVideoClip([video] + subtitle_clips, size=video_size)

    # 导出
    final.write_videofile(
        output_file,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        threads=8,
        ffmpeg_params=["-pix_fmt", "yuv420p"]
    )
