import argparse
import os
import json
import whisper_timestamped as whisper
import torch
from threading import Thread
from queue import Queue
import time

class ParallelProcessor:
    def __init__(self, device_id, wav_files, wav_dir, json_dir, model_path, result_queue):
        self.device_id = device_id
        self.wav_files = wav_files
        self.wav_dir = wav_dir
        self.json_dir = json_dir
        self.model_path = model_path
        self.result_queue = result_queue
        self.processed_count = 0
        self.total_count = len(wav_files)

    def load_model(self):
        device = torch.device(f"cuda:{self.device_id}")
        if os.path.exists(self.model_path):
            model = whisper.load_model(self.model_path, device=device)
        else:
            print(f"[GPU {self.device_id}] Model file not found at {self.model_path}")
            print(f"[GPU {self.device_id}] Loading default model...")
            model = whisper.load_model("large-v3", device=device)
        return model

    def process_files(self):
        device = torch.device(f"cuda:{self.device_id}")
        model = self.load_model()
        print(f"[GPU {self.device_id}] Model loaded on {device}")

        for wav_file in self.wav_files:
            wav_path = os.path.join(self.wav_dir, wav_file)
            json_file = os.path.splitext(wav_file)[0] + '.json'
            json_path = os.path.join(self.json_dir, json_file)

            # Check if JSON file already exists
            if os.path.exists(json_path):
                print(f"[GPU {self.device_id}] Skipped: {wav_file} (already exists)")
                self.result_queue.put(('skipped', wav_file))
                self.processed_count += 1
                continue

            print(f"[GPU {self.device_id}] Processing: {wav_file}")

            try:
                audio = whisper.load_audio(wav_path)
                result = whisper.transcribe(model, audio, language="zh")

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)

                print(f"[GPU {self.device_id}] Success: {json_file}")
                self.result_queue.put(('success', wav_file))
                self.processed_count += 1
            except Exception as e:
                print(f"[GPU {self.device_id}] Failed: {wav_file} - {str(e)}")
                self.result_queue.put(('failed', wav_file))
                self.processed_count += 1

def main():
    parser = argparse.ArgumentParser(description='Convert WAV files to JSON using ASR')
    parser.add_argument('--wav_dir', type=str, required=True, help='Directory containing WAV audio files')
    args = parser.parse_args()

    wav_dir = args.wav_dir
    json_dir = os.path.join(wav_dir, 'json')

    if not os.path.exists(wav_dir):
        print(f"Error: Directory does not exist: {wav_dir}")
        return

    if not os.path.exists(json_dir):
        os.makedirs(json_dir)
        print(f"Created directory: {json_dir}")

    print(f"Processing WAV files in: {wav_dir}")
    print(f"Output directory: {json_dir}")
    print()

    wav_files = [f for f in os.listdir(wav_dir) if f.lower().endswith('.wav')]

    if len(wav_files) == 0:
        print("No WAV files found in the directory.")
        return

    print(f"Found {len(wav_files)} WAV file(s)")
    print("Using dual GPU parallel processing (GPU 0 and GPU 1)")
    print()

    # Split files into two groups
    mid = (len(wav_files) + 1) // 2
    files_gpu0 = wav_files[:mid]
    files_gpu1 = wav_files[mid:]

    print(f"GPU 0 will process {len(files_gpu0)} file(s)")
    print(f"GPU 1 will process {len(files_gpu1)} file(s)")
    print()

    model_path = "E:\\HuggingFace\\models\\openai\\whisper-large-v3\\pytorch_model.bin"

    # Queue for collecting results
    result_queue = Queue()

    # Create processors for both GPUs
    processor0 = ParallelProcessor(0, files_gpu0, wav_dir, json_dir, model_path, result_queue)
    processor1 = ParallelProcessor(1, files_gpu1, wav_dir, json_dir, model_path, result_queue)

    # Start threads
    thread0 = Thread(target=processor0.process_files)
    thread1 = Thread(target=processor1.process_files)
    thread0.start()
    thread1.start()

    # Monitor progress
    success_count = 0
    failed_count = 0
    skipped_count = 0
    total_processed = 0 
    total_files = len(wav_files)

    # Monitor loop
    while thread0.is_alive() or thread1.is_alive():
        time.sleep(1)
        total_processed = processor0.processed_count + processor1.processed_count
        progress = (total_processed / total_files) * 100
        print(f"\rProgress: {total_processed}/{total_files} ({progress:.1f}%) - Success: {success_count}, Failed: {failed_count}, Skipped: {skipped_count}", end='', flush=True)

    # Collect remaining results from queue
    while not result_queue.empty():
        status, filename = result_queue.get()
        if status == 'success':
            success_count += 1
        elif status == 'failed':
            failed_count += 1
        elif status == 'skipped':
            skipped_count += 1

    # Wait for threads to finish
    thread0.join()
    thread1.join()

    total_processed = processor0.processed_count + processor1.processed_count
    print(f"\rProgress: {total_processed}/{total_files} (100.0%) - Success: {success_count}, Failed: {failed_count}, Skipped: {skipped_count}")
    print()
    print(f"Conversion completed.")
    print(f"Total files: {total_files}")
    print(f"Successfully processed: {success_count}")
    print(f"Failed: {failed_count}")
    print(f"Skipped (already exists): {skipped_count}")

if __name__ == "__main__":
    main()
