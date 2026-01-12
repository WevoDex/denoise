import os
import subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from tqdm import tqdm

# --- CONFIGURATION ---
INPUT_FOLDER = "OSHO_X_Clean"      # Where your cleaned WAVs are
OUTPUT_FOLDER = "OSHO_Final_Opus"  # Where the Opus files go

# Your Exact FFmpeg Settings
BITRATE = "48k"
SAMPLE_RATE = "24000"
CHANNELS = "1"
APPLICATION = "audio"
# ---------------------

def convert_file(file_info):
    input_file, output_folder = file_info
    
    # --- NAMING LOGIC ---
    # Input:  "OSHO...01.mp3_clean.wav"
    # Target: "OSHO...01.opus"
    
    # 1. Get the stem (removes .wav) -> "OSHO...01.mp3_clean"
    temp_name = input_file.stem 
    
    # 2. Remove ".mp3_clean" or "_clean" to get the clean original name
    original_name = temp_name.replace(".mp3_clean", "").replace("_clean", "")
    
    # 3. Add .opus
    output_file = output_folder / f"{original_name}.opus"
    
    # The FFmpeg Command
    command = [
        "ffmpeg", 
        "-y", 
        "-v", "error",              # Hide logs, show only errors
        "-i", str(input_file),
        "-c:a", "libopus", 
        "-b:a", BITRATE, 
        "-vbr", "on", 
        "-ac", CHANNELS, 
        "-ar", SAMPLE_RATE, 
        "-application", APPLICATION,
        str(output_file)
    ]

    try:
        subprocess.run(command, check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    input_path = Path(INPUT_FOLDER)
    output_path = Path(OUTPUT_FOLDER)
    output_path.mkdir(exist_ok=True)

    # Find all WAV files
    files = list(input_path.glob("*.wav"))
    
    # Use all CPU cores for maximum speed
    num_cores = multiprocessing.cpu_count()
    
    print(f"🚀 Converting {len(files)} files to OPUS on {num_cores} CPU cores...")
    print(f"   Settings: {BITRATE}bps | {SAMPLE_RATE}Hz | Mono")

    tasks = [(f, output_path) for f in files]

    # Run in parallel with a Progress Bar
    with ProcessPoolExecutor(max_workers=num_cores) as executor:
        results = list(tqdm(
            executor.map(convert_file, tasks), 
            total=len(files), 
            unit="file"
        ))

    print("\n🎉 Conversion Complete!")
    print(f"📂 Output Folder: {OUTPUT_FOLDER}")

if __name__ == "__main__":
    main()
