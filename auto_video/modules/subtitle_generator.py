# 生成srt文件
def generate_srt(sentences, durations, output):

    start = 0

    with open(output, "w", encoding="utf-8") as f:

        for i, (sentence, dur) in enumerate(zip(sentences, durations)):

            end = start + dur

            f.write(f"{i+1}\n")
            f.write(f"{format_time(start)} --> {format_time(end)}\n")
            f.write(sentence + "\n\n")

            start = end

def format_time(sec):

    ms = int((sec % 1) * 1000)
    s = int(sec) % 60
    m = int(sec // 60) % 60
    h = int(sec // 3600)

    return f"{h:02}:{m:02}:{s:02},{ms:03}"