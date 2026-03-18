import librosa
from pydub import AudioSegment


def get_durations(audio_files):

    durations = []

    for f in audio_files:

        duration = librosa.get_duration(path=f)

        durations.append(duration)

    return durations


def merge_audio(audio_files, output_path):

    combined = AudioSegment.empty()

    for f in audio_files:
        combined += AudioSegment.from_wav(f)

    combined.export(output_path, format="wav")