import os
import subprocess
from pathlib import Path
import time

# --- FINAL CONFIGURATION ---
INPUT_FOLDER = "OSHO_X_Clean"      # The folder with huge WAVs
OUTPUT_FOLDER = "OSHO_Final"       # The folder for small MP3s

# 1. Bitrate: 64k 
# (Slightly higher than original 48k to ensure we don't lose the clarity the AI added)
BITRATE = "64k"                   

# 2. Sample Rate: 22050
# (Matches your original file. No need for 48000.)
TARGET_SAMPLE_RATE = "22050"       
# ---------------------------

def main():
    input_path = Path(INPUT_FOLDER)
    output_path = Path(OUTPUT_FOLDER)
    output_path.mkdir(exist_ok=True)

    files = list(input_path.glob("*.wav"))
    total_files = len(files)
    
    print(f"Compressing {total_files} files to Optimized MP3 (Mono, {TARGET_SAMPLE_RATE}Hz)...")

    for i, file_path in enumerate(files):
        start_time = time.time()
        
        # Name the file .mp3
        new_name = file_path.stem.replace(".mp3_clean", "") + "_clean.mp3"
        output_file = output_path / new_name
        
        print(f"[{i+1}/{total_files}] Processing {file_path.name}...")

        # FFmpeg Command
        command = [
            "ffmpeg", 
            "-y",
            "-i", str(file_path),       # Input (Huge WAV)
            "-codec:a", "libmp3lame",   # Encoder
            "-b:a", BITRATE,            # 64k Bitrate
            "-ar", TARGET_SAMPLE_RATE,  # Downsample to 22050 Hz
            "-ac", "1",                 # <--- FORCE MONO (Crucial for size reduction)
            "-v", "error", 
            str(output_file)
        ]

        try:
            subprocess.run(command, check=True)
            elapsed = time.time() - start_time
            
            # Show size reduction
            old_size = file_path.stat().st_size / (1024*1024)
            new_size = output_file.stat().st_size / (1024*1024)
            
            print(f"   ✅ Done in {elapsed:.1f}s")
            print(f"   📉 Size: {old_size:.1f}MB -> {new_size:.1f}MB")
            
        except subprocess.CalledProcessError as e:
            print(f"   ❌ Error: {e}")

    print(f"\n🎉 Finished! Your small, clean files are in '{OUTPUT_FOLDER}'")

if __name__ == "__main__":
    main()
