import sounddevice as sd
import wavio
import speech_recognition as sr
import pyttsx3
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Text-to-speech setup
engine = pyttsx3.init()
engine.setProperty('rate', 170)   # speaking speed
engine.setProperty('volume', 1.0) # max volume

# Function to make Yathi speak
def speak(text):
    print("🧠 Yathi:", text)
    engine.say(text)
    engine.runAndWait()

# Record your voice and save to file
def record_audio(duration=5, filename="input.wav"):
    print("🎙️ Listening... Speak now!")
    sample_rate = 44100
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=2)
    sd.wait()
    wavio.write(filename, recording, sample_rate, sampwidth=2)
    print("✅ Recording complete")

# Convert recorded voice to text
def listen_to_user():
    recognizer = sr.Recognizer()
    record_audio()
    with sr.AudioFile("input.wav") as source:
        audio = recognizer.record(source)
    try:
        text = recognizer.recognize_google(audio)
        print("🗣️ You said:", text)
        return text
    except sr.UnknownValueError:
        speak("Sorry, I didn’t catch that. Please repeat.")
        return ""
    except sr.RequestError:
        speak("Network error. Please check your internet.")
        return ""

# Process user command with AI
def ask_yathi(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are Yathi, a helpful and friendly AI voice assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        answer = response.choices[0].message.content
        return answer
    except Exception as e:
        return f"Error: {e}"

# Main function
def start_yathi():
    speak("Hello, I am Yathi, your AI assistant. How can I help you today?")
    while True:
        command = listen_to_user()
        if not command:
            continue
        if "exit" in command.lower() or "quit" in command.lower():
            speak("Goodbye! Have a nice day.")
            break
        reply = ask_yathi(command)
        speak(reply)

if __name__ == "__main__":
    start_yathi()
