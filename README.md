## Speech Segmentation from Audio
### Project Overview

This project provides a Python-based audio processing pipeline that automatically detects speech segments in audio and video files and extracts them into individual audio clips. It is designed for efficiently processing podcasts, interviews, lectures, and other speech-based media content.

Features

Audio Extraction: Extract audio from video files (MP4, AVI, MOV, MKV) and convert various audio formats to WAV.

Speech Detection: Automatically identify speech segments using energy-based audio signal processing.

Audio Segmentation: Split audio files into smaller clips based on detected speech boundaries.

Visualization: Generate plots showing speech detection results and energy analysis.

Batch Processing: Support for processing multiple files with organized output.

Technical Specifications

Input Formats: MP4, AVI, MOV, MKV, WAV, MP3, M4A, FLAC, AAC

Output Format: WAV (16kHz, 16-bit PCM, mono)

Sample Rate: 16,000 Hz

Channels: Mono

Speech Detection: Energy-based thresholding with adaptive calibration

Project Structure
``` bash
speech_segmentation/
├── src/
│   ├── main.py                   # Main pipeline orchestrator
│   ├── audio_extractor.py        # Audio extraction from video/audio files
│   ├── speech_detector.py        # Speech segment detection
│   ├── audio_segmenter.py        # Audio file segmentation
│   ├── test_audio_extraction.py  # Audio extraction testing
│   └── debug_input.py            # Directory structure debugging
├── input/                        # Input media files directory
├── output/                       # Processing results
│   ├── extracted_audio/          # Extracted/converted audio files
│   ├── segments/                 # Individual speech segments
│   └── timestamps.json           # Speech segment timestamps
├── requirements.txt              # Python dependencies
└── README.md                     # Project documentation
```

Installation
Prerequisites

Python 3.8 or higher

FFmpeg (required for audio processing)

FFmpeg Installation

Windows:
```bash
Download from ffmpeg.org
```
Add FFmpeg to system PATH

Verify installation:
```bash
ffmpeg -version
```


Python Dependencies

Create a virtual environment:
```bash
python -m venv venv
```


Activate the environment:

Windows:
```bash
venv\Scripts\activate
```


Install dependencies:
```bash
pip install -r requirements.txt
```
Dependencies List
```bash
librosa>=0.10.0 – Audio analysis and processing

pydub>=0.25.1 – Audio file manipulation

numpy>=1.24.0 – Numerical computations

scipy>=1.10.0 – Scientific computing

soundfile>=0.12.0 – Audio file I/O

ffmpeg-python>=0.2.0 – FFmpeg integration

matplotlib>=3.7.0 – Visualization and plotting
```

Usage
Basic Usage

Place your audio/video files in the input directory.

###Run the main pipeline:

python src/main.py input/your_file.mp4

Command Line Options
# Process specific file with custom output directory
python src/main.py input/your_file.mp4 -o custom_output

# Process audio file
python src/main.py input/your_audio.wav

# Get help
python src/main.py --help

Individual Component Testing

Test Audio Extraction:

python src/test_audio_extraction.py


Test Speech Detection:

python src/speech_detector.py


Debug Directory Structure:

python src/debug_input.py

Output Structure

After processing, the output directory will contain:

extracted_audio/ – Converted WAV files from input media

segments/ – Individual speech segment files (segment_01.wav, segment_02.wav, etc.)

timestamps.json – JSON file containing detected speech segments with start/end times

detection_plot.png – Visualization of speech detection results (optional)

###Timestamps JSON Format
[
  {"start": 1.25, "end": 3.80},
  {"start": 7.10, "end": 10.45},
  {"start": 15.00, "end": 18.75}
]

### Configuration
Speech Detection Parameters

Modify parameters in speech_detector.py:

energy_threshold_ratio – Ratio of maximum energy for speech detection (default: 0.03)

silence_duration – Minimum silence duration to split segments in seconds (default: 0.3)

min_segment_duration – Minimum speech segment duration in seconds (default: 0.5)

frame_length – Analysis frame length in samples (default: 1024)

hop_length – Hop length between frames in samples (default: 256)

Audio Extraction Parameters

Modify parameters in audio_extractor.py:

sample_rate – Target sample rate in Hz (default: 16000)

channels – Number of audio channels (default: 1 for mono)

### Algorithm Details
Speech Detection Methodology

Audio Preprocessing: Convert input to 16kHz mono WAV format.

Energy Calculation: Compute short-time energy using RMS analysis.

Threshold Calibration: Calculate adaptive threshold based on audio characteristics.

Frame Classification: Identify speech frames where energy exceeds threshold.

Segment Formation: Group consecutive speech frames into segments.

Segment Filtering: Merge nearby segments and remove short segments.

Energy-Based Detection

The system uses Root Mean Square (RMS) energy calculated over short time frames. Speech segments are identified when the energy exceeds an adaptive threshold calculated as:

threshold = max(max_energy * threshold_ratio, mean_energy * 2)


This ensures robust detection across varying audio quality and background noise conditions.