import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import sounddevice as sd #Talks to your Microphone
import soundfile as sf #Saves the recording as .wav file
import numpy as np #Audio data is just big array of numbers, numpy handles it
import uuid #generates a unique ID for each session
from datetime import datetime
from config import SAMPLE_RATE, CHANNELS, DATA_DIR
from rich.console import Console #Beautiful terminal output instead of plain print
from rich.panel import Panel

console = Console()

#Generate a unique session ID with timestamps.
def generate_session_id():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"session_{timestamp}_{unique_id}"

def record_answer(question: str, max_seconds: int = 120) -> dict:
    """ Record user's spoken answer to an interview question
        Args:
            question: The interview question being answered
            max_seconds: Maximum recording time in secons (default 2 mins)
        
        Return:
            dict with session_id, file_path, duration, question
    """
    #Generate session info
    session_id = generate_session_id()
    file_path = os.path.join(DATA_DIR, f"{session_id}.wav")

    #Make sure data directory exists
    os.makedirs(DATA_DIR, exist_ok = True)

    #Show the question to user
    console.print(Panel(
        f"[bold blue]Interview Question[/bold blue]",
        border_style="blue"
    ))

    console.print("\n[bold green]Press ENTER to start recording...[/bold green]")
    input()

    console.print("[bold red]🔴 Recording... Press ENTER again to stop[/bold red]\n")

    #Start recording
    recording_data = []
    stop_recording = False

    def audio_callback(indata, frames, time, status):
        """This function is called automatically for each audio chunk."""
        if status:
            console.print(f"[red]Audio status: {status}[/red]")
        recording_data.append(indata.copy())
    
    #Open audio stream
    with sd.InputStream(
        samplerate=SAMPLE_RATE, 
        channels=CHANNELS,
        callback=audio_callback,
        dtype=np.float32 
    ):
        input()
    
    #Combine all audio chunks into one array
    audio_array = np.concatenate(recording_data, axis = 0)
    duration = len(audio_array) / SAMPLE_RATE

    #Save to file
    sf.write(file_path, audio_array, SAMPLE_RATE)

    console.print(f"\n[bold green]✅ Recording saved![/bold green]")
    console.print(f"[dim]Duration: {duration:.1f} seconds | Session: {session_id}[/dim]\n")

    return {
        "session_id": session_id, 
        "file_path": file_path, 
        "duration": round(duration, 2),
        "question": question
    }

if __name__ == "__main__":
    result = record_answer(
        question = "Tell me about yourself and your background in software development"
    )
    print(result)