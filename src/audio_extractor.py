"""
Audio extraction module for handling video and audio files.
"""

import os
from pathlib import Path
import ffmpeg


class AudioExtractor:
    """Handles audio extraction from video files and format conversion."""
    
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wav', '.mp3', '.m4a', '.flac', '.aac']
    
    def extract_audio(self, input_path, output_dir):
        """Extract audio from input file and convert to standard format."""
        print(f"📥 Processing: {input_path}")
        
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        if input_path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"Unsupported format: {input_path.suffix}")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        output_filename = f"{input_path.stem}_extracted.wav"
        output_path = output_dir / output_filename
        
        try:
            print(f"   Converting to: {output_path.name}")
            
            (
                ffmpeg
                .input(str(input_path))
                .output(
                    str(output_path),
                    ac=self.channels,
                    ar=self.sample_rate,
                    acodec='pcm_s16le',
                    loglevel='quiet'
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            if output_path.exists():
                file_size = output_path.stat().st_size / (1024 * 1024)
                print(f"✅ Success: {output_path.name} ({file_size:.2f} MB)")
                return output_path
            else:
                raise Exception("Output file was not created")
                
        except ffmpeg.Error as e:
            error_message = e.stderr.decode() if e.stderr else str(e)
            raise Exception(f"FFmpeg error: {error_message}")
        except Exception as e:
            raise Exception(f"Error: {e}")


def extract_audio_from_video(input_file, output_dir):
    """Standalone function to extract audio."""
    extractor = AudioExtractor()
    input_path = Path(input_file)
    output_path = Path(output_dir)
    return extractor.extract_audio(input_path, output_path)


if __name__ == "__main__":
    # Find and process any audio/video file in input directory
    input_dir = Path("../input")
    output_dir = Path("../output/extracted_audio")
    
    print("🎵 Audio Extraction")
    print("=" * 30)
    
    # Find all supported files
    supported_files = []
    for format in ['.mp4', '.mp3', '.wav', '.m4a', '.avi', '.mov']:
        supported_files.extend(input_dir.glob(f"*{format}"))
    
    if not supported_files:
        print("❌ No supported files found in input/ directory")
        print("📁 Supported formats: .mp4, .mp3, .wav, .m4a, .avi, .mov")
        if input_dir.exists():
            print("Available files:")
            for file in input_dir.iterdir():
                print(f"   - {file.name}")
    else:
        for input_file in supported_files:
            print(f"\n🎯 Processing: {input_file.name}")
            try:
                result = extract_audio_from_video(input_file, output_dir)
                print(f"✅ SUCCESS: {result.name}")
            except Exception as e:
                print(f"❌ ERROR: {e}")