import sys
import threading
import pyaudio
import time
import matplotlib.pyplot as plt
import numpy as np
import speech_recognition
import wave
from speech_recognition import AudioData

stop_event=threading.Event()

def wait_for_enter():
    print("press enter to stop recording")
    stop_event.set()

def spinner():
    spinner_chars="|/-\\"
    idx = 0
    while not stop_event.is_set():
        sys.stdout.write("recording..."+spinner_chars[idx%len(spinner_chars)])
        sys.stdout.flush()
        idx+=1
        time.sleep(0.1)

    sys.stdout.write("stopped recording")

def record_until_enter():
    p=pyaudio.PyAudio()
    format=pyaudio.paInt16
    channels=1
    rate=16000
    frames_per_buffer=1024
    stream =p.open(format=format,channels=channels,rate=rate,input=True,frames_per_buffer=frames_per_buffer)
    frames=[]

    t1 = threading.Thread(target=wait_for_enter)
    t2 = threading.Thread(target=spinner)
    t1.start()
    t2.start()
    while not stop_event.is_set():
        try:
            data=stream.read(frames_per_buffer)
            frames.append(data)
        except Exception as e:
            print("error to read ",e)
            break
    stream.stop_stream()
    stream.close()
    sample_width = p.get_sample_size(format)
    p.terminate()
    t1.join()
    t2.join()

    audio_data = b"".join(frames)
    return audio_data,rate,sample_width

def save_audio(data,rate,width,filename="audio.wav"):
    with wave.open(filename,"wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print("saved file name")

def transcribe_audio(data,rate,width,filename="transcription.txt"):
    r = speech_recognition.Recognizer()
    audio=AudioData(data,rate,width)
    try:
        text = r.recognize_google(audio)
    except speech_recognition.UnknownValueError:
        text = "Could not understand the audio."
    except speech_recognition.RequestError as e:
        text = f"API Error: {e}"
        print("Transcription:", text)
    with open(filename, "w") as f:
        f.write(text)
    print(f"Saved: {filename}")

def show_waveform(data,rate):
    samples = np.frombuffer(data,dtype=np.int16)
    time_axis = np.linspace(0,len(samples)/rate,num=len(samples))
    plt.plot(time_axis,samples)
    plt.show()
    plt.title("Waveform")
    plt.xlabel("Time(Sec)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.show
if __name__ == "__main__":
    audio_data, rate, width = record_until_enter()
    save_audio(audio_data, rate, width)
    transcribe_audio(audio_data, rate, width)
    show_waveform(audio_data,rate)
    wait_for_enter()




