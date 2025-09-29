"""
Enhanced speech detection module using multiple audio features.
Combines energy, spectral features, and voice activity detection.
"""

import numpy as np
import librosa
from pathlib import Path
import matplotlib.pyplot as plt
import scipy.signal as signal


class EnhancedSpeechDetector:
    """Detects speech segments using multiple audio features."""
    
    def __init__(self, sample_rate=16000, frame_length=1024, hop_length=256):
        """
        Initialize enhanced speech detector.
        
        Args:
            sample_rate (int): Sample rate of audio (default: 16000 Hz)
            frame_length (int): Frame length for analysis (default: 1024 samples)
            hop_length (int): Hop length between frames (default: 256 samples)
        """
        self.sample_rate = sample_rate
        self.frame_length = frame_length
        self.hop_length = hop_length
        
        # Parameters for multi-feature detection
        self.energy_threshold_ratio = 0.005
        self.spectral_rolloff_threshold = 0.85
        self.zero_crossing_threshold = 0.1
        self.min_segment_duration = 0.3
        self.silence_duration = 0.4
        self.min_gap_frames = 5
        
    def detect_speech_segments(self, audio_path):
        """
        Detect speech segments using multiple features.
        
        Args:
            audio_path (Path): Path to audio file
            
        Returns:
            list: List of speech segments as [{"start": float, "end": float}, ...]
        """
        print(f"🎯 Analyzing audio for speech segments: {audio_path}")
        
        try:
            # Load audio file
            audio, sr = librosa.load(str(audio_path), sr=self.sample_rate)
            print(f"   Loaded audio: {len(audio)/sr:.2f} seconds, {sr} Hz")
            
            # Calculate multiple features
            features = self._extract_features(audio)
            
            # Combine features for speech detection
            speech_mask = self._combine_features(features)
            
            # Apply post-processing
            speech_mask = self._post_process_mask(speech_mask)
            
            # Convert to segments
            segments = self._mask_to_segments(speech_mask)
            
            # Filter segments
            segments = self._filter_segments(segments)
            
            print(f"✅ Detected {len(segments)} speech segments")
            
            # Plot results
            self._plot_detection_results(audio, features, speech_mask, segments, audio_path)
            
            return segments
            
        except Exception as e:
            print(f"❌ Error in speech detection: {e}")
            raise
    
    def _extract_features(self, audio):
        """
        Extract multiple audio features for speech detection.
        
        Args:
            audio (np.array): Audio signal
            
        Returns:
            dict: Dictionary of features
        """
        features = {}
        
        # 1. Energy (RMS)
        features['energy'] = librosa.feature.rms(
            y=audio, frame_length=self.frame_length, hop_length=self.hop_length
        )[0]
        
        # 2. Spectral centroid (brightness)
        features['spectral_centroid'] = librosa.feature.spectral_centroid(
            y=audio, sr=self.sample_rate, hop_length=self.hop_length
        )[0]
        
        # 3. Spectral rolloff (high-frequency content)
        features['spectral_rolloff'] = librosa.feature.spectral_rolloff(
            y=audio, sr=self.sample_rate, hop_length=self.hop_length,
            roll_percent=self.spectral_rolloff_threshold
        )[0]
        
        # 4. Zero crossing rate
        features['zcr'] = librosa.feature.zero_crossing_rate(
            y=audio, frame_length=self.frame_length, hop_length=self.hop_length
        )[0]
        
        # 5. Band energy ratio (speech typically has energy in 300-3000 Hz)
        S = np.abs(librosa.stft(audio, n_fft=self.frame_length, hop_length=self.hop_length))
        freqs = librosa.fft_frequencies(sr=self.sample_rate, n_fft=self.frame_length)
        
        # Low band: 0-300 Hz (mostly non-speech)
        low_mask = (freqs >= 0) & (freqs <= 300)
        # Speech band: 300-3000 Hz
        speech_mask = (freqs > 300) & (freqs <= 3000)
        # High band: 3000+ Hz
        high_mask = freqs > 3000
        
        features['low_energy'] = np.sum(S[low_mask, :], axis=0)
        features['speech_energy'] = np.sum(S[speech_mask, :], axis=0)
        features['high_energy'] = np.sum(S[high_mask, :], axis=0)
        
        # Speech-to-non-speech ratio
        with np.errstate(divide='ignore', invalid='ignore'):
            features['snr_ratio'] = np.where(
                features['low_energy'] > 0,
                features['speech_energy'] / features['low_energy'],
                10  # High value if no low energy
            )
        
        return features
    
    def _combine_features(self, features):
        """
        Combine multiple features to create speech mask.
        
        Args:
            features (dict): Dictionary of audio features
            
        Returns:
            np.array: Boolean mask of speech frames
        """
        energy = features['energy']
        spectral_centroid = features['spectral_centroid']
        zcr = features['zcr']
        snr_ratio = features['snr_ratio']
        
        # Normalize features
        energy_norm = (energy - np.min(energy)) / (np.max(energy) - np.min(energy) + 1e-8)
        centroid_norm = (spectral_centroid - np.min(spectral_centroid)) / (np.max(spectral_centroid) - np.min(spectral_centroid) + 1e-8)
        zcr_norm = (zcr - np.min(zcr)) / (np.max(zcr) - np.min(zcr) + 1e-8)
        snr_norm = np.clip(snr_ratio / 5.0, 0, 1)  # Normalize SNR ratio
        
        # Adaptive thresholds based on statistics
        energy_threshold = np.percentile(energy_norm, 30)  # Lower percentile
        centroid_threshold = np.percentile(centroid_norm, 40)
        zcr_threshold = np.percentile(zcr_norm, 60)  # Higher percentile for ZCR
        snr_threshold = 0.3
        
        print(f"   Adaptive thresholds - Energy: {energy_threshold:.3f}, "
              f"Centroid: {centroid_threshold:.3f}, ZCR: {zcr_threshold:.3f}")
        
        # Combine features with weights
        energy_mask = energy_norm > energy_threshold
        centroid_mask = centroid_norm > centroid_threshold
        zcr_mask = zcr_norm < zcr_threshold  # Speech typically has lower ZCR than noise
        snr_mask = snr_norm > snr_threshold
        
        # Combined mask (speech if majority of conditions are met)
        combined_mask = (energy_mask.astype(int) + 
                        centroid_mask.astype(int) + 
                        zcr_mask.astype(int) + 
                        snr_mask.astype(int)) >= 2
        
        return combined_mask
    
    def _post_process_mask(self, speech_mask):
        """
        Apply post-processing to clean up the speech mask.
        
        Args:
            speech_mask (np.array): Raw speech mask
            
        Returns:
            np.array: Processed speech mask
        """
        # 1. Remove very short speech segments
        min_speech_frames = int(0.2 * self.sample_rate / self.hop_length)  # 200ms
        speech_mask = self._remove_short_segments(speech_mask, min_speech_frames)
        
        # 2. Fill small gaps
        speech_mask = self._fill_small_gaps(speech_mask, self.min_gap_frames)
        
        # 3. Remove very short segments again after gap filling
        speech_mask = self._remove_short_segments(speech_mask, min_speech_frames)
        
        return speech_mask
    
    def _remove_short_segments(self, mask, min_frames):
        """Remove segments shorter than min_frames."""
        if not np.any(mask):
            return mask
        
        # Find segments
        segments = self._find_continuous_segments(mask)
        
        # Remove short segments
        for start, end in segments:
            if (end - start + 1) < min_frames:
                mask[start:end+1] = False
        
        return mask
    
    def _fill_small_gaps(self, mask, max_gap):
        """Fill gaps shorter than max_gap frames."""
        if not np.any(mask):
            return mask
        
        # Find gaps between speech segments
        segments = self._find_continuous_segments(mask)
        
        for i in range(len(segments) - 1):
            current_end = segments[i][1]
            next_start = segments[i+1][0]
            gap_size = next_start - current_end - 1
            
            if 0 < gap_size <= max_gap:
                mask[current_end+1:next_start] = True
        
        return mask
    
    def _find_continuous_segments(self, mask):
        """Find continuous segments in boolean mask."""
        segments = []
        start = None
        
        for i, value in enumerate(mask):
            if value and start is None:
                start = i
            elif not value and start is not None:
                segments.append((start, i-1))
                start = None
        
        if start is not None:
            segments.append((start, len(mask)-1))
        
        return segments
    
    def _mask_to_segments(self, speech_mask):
        """
        Convert speech mask to time segments.
        
        Args:
            speech_mask (np.array): Boolean mask of speech frames
            
        Returns:
            list: List of speech segments
        """
        segments = []
        frame_duration = self.hop_length / self.sample_rate
        
        speech_segments = self._find_continuous_segments(speech_mask)
        
        for start_frame, end_frame in speech_segments:
            start_time = start_frame * frame_duration
            end_time = (end_frame + 1) * frame_duration  # Include the full frame
            segments.append({"start": start_time, "end": end_time})
        
        return segments
    
    def _filter_segments(self, segments):
        """
        Filter segments by duration and merge close segments.
        
        Args:
            segments (list): Raw speech segments
            
        Returns:
            list: Filtered speech segments
        """
        if not segments:
            return []
        
        # Filter by minimum duration
        filtered = [s for s in segments if (s["end"] - s["start"]) >= self.min_segment_duration]
        
        # Merge close segments
        merged = []
        if filtered:
            current = filtered[0].copy()
            
            for seg in filtered[1:]:
                gap = seg["start"] - current["end"]
                if gap <= self.silence_duration:
                    current["end"] = seg["end"]
                else:
                    merged.append(current)
                    current = seg.copy()
            
            merged.append(current)
        
        # Round timestamps
        for seg in merged:
            seg["start"] = round(seg["start"], 2)
            seg["end"] = round(seg["end"], 2)
        
        return merged
    
    def _plot_detection_results(self, audio, features, speech_mask, segments, audio_path):
        """Plot detailed detection results."""
        try:
            fig, axes = plt.subplots(6, 1, figsize=(14, 12))
            time_axis = np.linspace(0, len(audio) / self.sample_rate, len(audio))
            frame_times = np.arange(len(speech_mask)) * (self.hop_length / self.sample_rate)
            
            # Plot 1: Audio waveform
            axes[0].plot(time_axis, audio, 'b', alpha=0.7, linewidth=0.5)
            axes[0].set_ylabel('Amplitude')
            axes[0].set_title(f'Audio Waveform: {audio_path.name}')
            axes[0].grid(True, alpha=0.3)
            
            # Plot 2: Energy
            axes[1].plot(frame_times, features['energy'], 'orange', linewidth=1)
            axes[1].set_ylabel('Energy')
            axes[1].grid(True, alpha=0.3)
            
            # Plot 3: Spectral Centroid
            axes[2].plot(frame_times, features['spectral_centroid'], 'green', linewidth=1)
            axes[2].set_ylabel('Spectral Centroid')
            axes[2].grid(True, alpha=0.3)
            
            # Plot 4: Zero Crossing Rate
            axes[3].plot(frame_times, features['zcr'], 'purple', linewidth=1)
            axes[3].set_ylabel('Zero Crossing Rate')
            axes[3].grid(True, alpha=0.3)
            
            # Plot 5: SNR Ratio
            axes[4].plot(frame_times, features['snr_ratio'], 'red', linewidth=1)
            axes[4].set_ylabel('SNR Ratio')
            axes[4].set_ylim(0, 10)
            axes[4].grid(True, alpha=0.3)
            
            # Plot 6: Detected segments
            for seg in segments:
                axes[5].axvspan(seg["start"], seg["end"], alpha=0.5, color='green')
            axes[5].set_xlabel('Time (s)')
            axes[5].set_ylabel('Speech')
            axes[5].set_yticks([])
            axes[5].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            plot_path = Path("output") / "enhanced_detection_plot.png"
            plot_path.parent.mkdir(parents=True, exist_ok=True)
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            print(f"📊 Enhanced detection plot saved: {plot_path}")
            
        except Exception as e:
            print(f"⚠️  Could not create enhanced plot: {e}")


def test_enhanced_detector():
    """Test the enhanced speech detector."""
    detector = EnhancedSpeechDetector()
    
    print("🧪 Testing Enhanced Speech Detector")
    print("=" * 50)
    
    # Find the latest extracted audio file
    output_dir = Path(__file__).parent.parent / "output" / "extracted_audio"
    audio_files = list(output_dir.glob("*.wav"))
    
    if not audio_files:
        print("❌ No audio files found in output directory")
        return
    
    test_audio = audio_files[-1]
    print(f"🔍 Using audio file: {test_audio.name}")
    
    try:
        segments = detector.detect_speech_segments(test_audio)
        print(f"\n📋 Detected segments:")
        for i, segment in enumerate(segments, 1):
            duration = segment["end"] - segment["start"]
            print(f"   {i:2d}. {segment['start']:6.2f}s - {segment['end']:6.2f}s "
                  f"(duration: {duration:5.2f}s)")
        
        total_speech = sum(seg["end"] - seg["start"] for seg in segments)
        audio_duration = len(librosa.load(str(test_audio), sr=16000)[0]) / 16000
        speech_percentage = (total_speech / audio_duration) * 100
        
        print(f"\n📊 Summary:")
        print(f"   Total audio duration: {audio_duration:.2f}s")
        print(f"   Total speech detected: {total_speech:.2f}s")
        print(f"   Speech percentage: {speech_percentage:.1f}%")
        print(f"   Number of segments: {len(segments)}")
            
    except Exception as e:
        print(f"❌ Test error: {e}")


if __name__ == "__main__":
    test_enhanced_detector()