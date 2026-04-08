import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import whisper
import time 
from config import WHISPER_MODEL
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

def load_whisper_model():
    """
    Load Whisper model into memory.
    This happens once when the app starts - not every transcription.
    """
    console.print(f"\n[bold blue]Loading Whisper Model ({WHISPER_MODEL})...[/bold blue]")

    start = time.time()
    model = whisper.load_model(WHISPER_MODEL)
    elapsed = time.time() - start

    console.print(f"[bold green]✅ Whisper model loaded in {elapsed:.1f}s[/bold green]\n")
    return model

def transcribe_audio(model, file_path: str) -> dict:
    """
    Trancribe a .wav audio file to textusing Whisper.

    Args:
        model: Loaded Whisper model
        file_path: Path to the .waz file
    
    Returns:
        dict with transcript text, language, and segments
    """

    if not os.path.exists(file_path):
        console.print(f"[bold red]❌ Audio file not found: {file_path}[/bold red]")
        return None
    
    console.print(f"[bold blue]🎙️ Transcribing audio...[/bold blue]")
    start = time.time()

    result = model.transcribe(
        file_path,                    
        language = "en",              #Force English for accuracy
        verbose = False,              #Don't print internal logs
        fp16 = False                  #Use fp32 - safer for CPU
    )

    elapsed = time.time() - start
    transcript = result["text"].strip()
    console.print(f"[bold green]✅ Transcription complete in {elapsed:.1f}s[/bold green]\n")

    #Show transcript in a nice panel
    console.print("[bold]📝 What you said:[/bold]")
    console.print(f"[italic]{transcript}[/italic]\n")

    return {
        "transcript": transcript, 
        "language": result.get("language", "en"), 
        "segments": result.get("segments", []), 
        "duration_processed": elapsed
    }

def get_transcript_stats(transcript: str) -> dict:
    """
    Get basic statistics about the transcript.

    Args:
        transcript: The transcribed text

        Returns:
            dict with word count, sentence count, unique words
    """

    words = transcript.split()
    sentence = [s.strip() for s in transcript.split('.') if s.strip()]
    unique_words = set(w.lower() for w in words)

    #Common filler words to detect
    filler_words = [
        "um", "uh", "like", "you know", "basically",
        "literally", "actually", "so", "right", "okay"
    ]

    filler_found = []
    transcript_lower = transcript.lower()
    for filler in filler_words:
        count = transcript_lower.split().count(filler)
        if count > 0:
            filler_found.append({"word": filler, "count": count})
    
    stats = {
        "word_count": len(words),
        "sentence_count": len(sentence),
        "unique_word_count": len(unique_words),
        "vocabulary_richness": round(len(unique_words) / max(len(words), 1), 2),
        "filler_words": filler_found,
        "total_fillers": sum(f["count"] for f in filler_found)
    }

    return stats

if __name__ == "__main__":
    import sys
    
    # Load model once
    model = load_whisper_model()
    
    # Use latest recording from data/ folder
    data_dir = "data"
    files = sorted(os.listdir(data_dir))
    
    if not files:
        console.print("[red]No recordings found in data/ folder. Run recorder.py first.[/red]")
        sys.exit(1)
    
    latest_file = os.path.join(data_dir, files[-1])
    console.print(f"[dim]Using file: {latest_file}[/dim]\n")
    
    # Transcribe
    result = transcribe_audio(model, latest_file)
    
    if result:
        # Get stats
        stats = get_transcript_stats(result["transcript"])
        
        console.print("[bold]📊 Transcript Stats:[/bold]")
        console.print(f"  Words spoken: {stats['word_count']}")
        console.print(f"  Unique words: {stats['unique_word_count']}")
        console.print(f"  Vocabulary richness: {stats['vocabulary_richness']}")
        
        if stats['filler_words']:
            console.print(f"\n[yellow]⚠️  Filler words detected:[/yellow]")
            for f in stats['filler_words']:
                console.print(f"  '{f['word']}' used {f['count']} time(s)")
        else:
            console.print("\n[green]✅ No filler words detected![/green]")