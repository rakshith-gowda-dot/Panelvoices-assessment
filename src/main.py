#!/usr/bin/env python3
"""
Main script for speech segmentation from audio/video files.
Orchestrates the entire pipeline: extraction → detection → segmentation.
"""

import os
import sys
import json
import argparse
from pathlib import Path

# Add the src directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from audio_extractor import AudioExtractor
from speech_detector import SpeechDetector
from audio_segmenter import AudioSegmenter


class SpeechSegmentationPipeline:
    """
    Main pipeline class that coordinates the speech segmentation process.
    """
    
    def __init__(self, input_path, output_dir="output"):
        """
        Initialize the pipeline with input and output paths.
        
        Args:
            input_path (str): Path to input audio/video file
            output_dir (str): Root output directory
        """
        self.input_path = Path(input_path)
        self.output_dir = Path(output_dir)
        
        # Create output subdirectories
        self.extracted_audio_dir = self.output_dir / "extracted_audio"
        self.segments_dir = self.output_dir / "segments"
        self.timestamps_file = self.output_dir / "timestamps.json"
        
        # Create directories if they don't exist
        self.extracted_audio_dir.mkdir(parents=True, exist_ok=True)
        self.segments_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.audio_extractor = AudioExtractor()
        self.speech_detector = SpeechDetector()
        self.audio_segmenter = AudioSegmenter()
        
        print(f"🚀 Speech Segmentation Pipeline Initialized")
        print(f"   Input: {self.input_path}")
        print(f"   Output: {self.output_dir}")
    
    def run(self):
        """
        Execute the complete speech segmentation pipeline.
        
        Returns:
            dict: Pipeline results including paths to outputs
        """
        print("\n" + "="*50)
        print("STARTING SPEECH SEGMENTATION PIPELINE")
        print("="*50)
        
        try:
            # Step 1: Extract audio from video (if needed)
            print("\n📹 STEP 1: Audio Extraction")
            audio_path = self._extract_audio()
            
            # Step 2: Detect speech segments
            print("\n🎯 STEP 2: Speech Detection")
            speech_segments = self._detect_speech(audio_path)
            
            # Step 3: Segment and export audio clips
            print("\n✂️  STEP 3: Audio Segmentation")
            segment_files = self._segment_audio(audio_path, speech_segments)
            
            # Step 4: Save timestamps
            print("\n💾 STEP 4: Saving Results")
            self._save_timestamps(speech_segments)
            
            # Return results
            results = {
                'input_file': str(self.input_path),
                'extracted_audio': str(audio_path),
                'speech_segments': speech_segments,
                'segment_files': segment_files,
                'timestamps_file': str(self.timestamps_file)
            }
            
            self._print_summary(results)
            return results
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            raise
    
    def _extract_audio(self):
        """Extract audio from input file."""
        if not self.input_path.exists():
            raise FileNotFoundError(f"Input file not found: {self.input_path}")
        
        return self.audio_extractor.extract_audio(
            input_path=self.input_path,
            output_dir=self.extracted_audio_dir
        )
    
    def _detect_speech(self, audio_path):
        """Detect speech segments in audio file."""
        return self.speech_detector.detect_speech_segments(audio_path)
    
    def _segment_audio(self, audio_path, speech_segments):
        """Segment audio based on detected speech timestamps."""
        return self.audio_segmenter.segment_audio(
            audio_path=audio_path,
            segments=speech_segments,
            output_dir=self.segments_dir
        )
    
    def _save_timestamps(self, speech_segments):
        """Save speech timestamps to JSON file."""
        with open(self.timestamps_file, 'w') as f:
            json.dump(speech_segments, f, indent=2)
        print(f"✅ Timestamps saved to: {self.timestamps_file}")
    
    def _print_summary(self, results):
        """Print pipeline execution summary."""
        print("\n" + "="*50)
        print("PIPELINE COMPLETED SUCCESSFULLY! 🎉")
        print("="*50)
        print(f"📊 Summary:")
        print(f"   • Input file: {results['input_file']}")
        print(f"   • Extracted audio: {results['extracted_audio']}")
        print(f"   • Speech segments detected: {len(results['speech_segments'])}")
        print(f"   • Segment files created: {len(results['segment_files'])}")
        print(f"   • Timestamps file: {results['timestamps_file']}")
        print(f"\n📁 Output location: {self.output_dir}/")


def main():
    """Main function to run the pipeline from command line."""
    parser = argparse.ArgumentParser(description='Speech Segmentation from Audio/Video')
    parser.add_argument('input_path', help='Path to input audio/video file')
    parser.add_argument('-o', '--output', default='output', 
                       help='Output directory (default: output)')
    
    args = parser.parse_args()
    
    # Run the pipeline
    pipeline = SpeechSegmentationPipeline(
        input_path=args.input_path,
        output_dir=args.output
    )
    
    results = pipeline.run()


if __name__ == "__main__":
    main()