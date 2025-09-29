"""
Test script for audio extraction functionality.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from audio_extractor import AudioExtractor


def main():
    """Main test function."""
    print("🎵 Audio Extraction Test")
    print("=" * 50)
    
    # Initialize extractor
    extractor = AudioExtractor(sample_rate=16000, channels=1)
    
    # Get the project root directory (parent of src)
    project_root = Path(__file__).parent.parent
    input_dir = project_root / "input"
    
    print(f"🔍 Looking for files in: {input_dir}")
    
    # Check if input directory exists
    if not input_dir.exists():
        print("❌ Input directory not found. Creating it...")
        input_dir.mkdir(parents=True, exist_ok=True)
        print("📁 Please place your audio/video files in the 'input' directory")
        print(f"📍 Directory: {input_dir}")
        return
    
    # Look for media files in input directory
    media_files = list(input_dir.glob("*.*"))
    media_files = [f for f in media_files if f.suffix.lower() in extractor.supported_formats]
    
    if not media_files:
        print("❌ No media files found in 'input' directory.")
        print("📁 Files in input directory:")
        all_files = list(input_dir.glob("*.*"))
        if all_files:
            for file in all_files:
                print(f"   - {file.name} (extension: {file.suffix})")
        else:
            print("   (empty directory)")
        
        print("\n💡 Supported formats:", extractor.supported_formats)
        print("\n📝 Please place your MP3 file in this directory:")
        print(f"   {input_dir}")
        return
    
    print(f"📁 Found {len(media_files)} media file(s) in input directory:")
    for i, media_file in enumerate(media_files, 1):
        file_size = media_file.stat().st_size / (1024 * 1024)  # Size in MB
        print(f"   {i}. {media_file.name} ({media_file.suffix}, {file_size:.2f} MB)")
    
    # Process each file
    for media_file in media_files:
        print(f"\n{'='*50}")
        print(f"Processing: {media_file.name}")
        print(f"{'='*50}")
        
        try:
            # Create output directory in project root
            output_dir = project_root / "output" / "extracted_audio"
            
            # Extract audio
            output_path = extractor.extract_audio(media_file, output_dir)
            
            # Get audio information
            audio_info = extractor.get_audio_info(output_path)
            print(f"\n📊 Extracted Audio Information:")
            print(f"   • File: {output_path.name}")
            print(f"   • Size: {output_path.stat().st_size / (1024 * 1024):.2f} MB")
            print(f"   • Duration: {audio_info.get('duration', 'Unknown')} seconds")
            print(f"   • Sample Rate: {audio_info.get('sample_rate', 'Unknown')} Hz")
            print(f"   • Channels: {audio_info.get('channels', 'Unknown')}")
            print(f"   • Codec: {audio_info.get('codec', 'Unknown')}")
            
            print(f"✅ SUCCESS: Audio extracted to {output_path}")
            
        except Exception as e:
            print(f"❌ FAILED: {e}")
    
    print(f"\n🎉 Test completed!")


if __name__ == "__main__":
    main()