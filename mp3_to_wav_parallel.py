import subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from tqdm import tqdm

# --- CONFIGURATION ---
INPUT_FOLDER = "OSHO_X"
OUTPUT_FOLDER = "OSHO_X_Clean" # This is your staging folder for the AI
# ---------------------

def convert_to_optimized_wav(file_info):
    input_file, output_folder = file_info
    
    # Naming: OSHO_01.mp3 -> OSHO_01.wav
    output_file = output_folder / (input_file.stem + ".wav")
    
    command = [
        "ffmpeg", "-y", 
        "-i", str(input_file),
        
        # --- DeepFilterNet OPTIMIZATIONS ---
        "-c:a", "pcm_s16le",   # Standard 16-bit WAV (Perfect for AI)
        "-ar", "48000",        # Force 48kHz (DeepFilterNet's native speed)
        # -----------------------------------
        
        "-v", "error",         # Hide messy logs
        str(output_file)
    ]

    try:
        subprocess.run(command, check=True)
        return True
    except:
        return False

def main():
    in_path = Path(INPUT_FOLDER)
    out_path = Path(OUTPUT_FOLDER)
    out_path.mkdir(exist_ok=True, parents=True)

    files = list(in_path.glob("*.mp3"))
    
    if not files:
        print(f"⚠️  No .mp3 files found in '{INPUT_FOLDER}'")
        return

    num_cores = multiprocessing.cpu_count()
    
    print(f"🚀 Preparing {len(files)} files for DeepFilterNet...")
    print(f"   ⚙️  Format: WAV 48kHz (AI Native)")

    tasks = [(f, out_path) for f in files]

    with ProcessPoolExecutor(max_workers=num_cores) as executor:
        list(tqdm(
            executor.map(convert_to_optimized_wav, tasks), 
            total=len(files), 
            unit="file"
        ))

    print(f"\n✅ All files ready for GPU processing in: {OUTPUT_FOLDER}")

if __name__ == "__main__":
    main()
