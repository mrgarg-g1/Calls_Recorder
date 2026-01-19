# Speaker Diarization - Advanced Feature

## 🎯 What is Speaker Diarization?

Speaker diarization identifies **who spoke when** in your recordings. Instead of getting a single transcript, you'll see:

```
[SPEAKER_00]
Good morning everyone. Let's start the meeting.

[SPEAKER_01]
Thanks for joining. I have some updates to share.

[SPEAKER_00]
Great, please go ahead.

[SPEAKER_01]
We completed the project milestone yesterday...
```

This is **enterprise-level technology** used by professional transcription services!

## 📋 Requirements

### 1. Additional Python Packages

Install the speaker diarization dependencies:

```powershell
# Activate your virtual environment first
.\.venv\Scripts\activate

# Install diarization packages (this will take a few minutes)
pip install -r requirements-diarization.txt
```

This installs:
- **pyannote.audio** - State-of-the-art speaker diarization
- **torch** - Deep learning framework (CPU or GPU)
- **torchaudio** - Audio processing for PyTorch
- **huggingface-hub** - Model download and authentication

### 2. HuggingFace Account & Token

The diarization model requires a (free) HuggingFace account:

**Step 1:** Create Account
- Go to https://huggingface.co/join
- Sign up (it's free!)

**Step 2:** Accept Model Terms
- Visit https://huggingface.co/pyannote/speaker-diarization-3.1
- Click "Agree and access repository"

**Step 3:** Create Access Token
- Go to https://huggingface.co/settings/tokens
- Click "New token"
- Name it: "Teams Transcriber"
- Permission: "Read" (default)
- Click "Create token"
- **Copy the token** (you won't see it again!)

**Step 4:** Set Environment Variable
```powershell
# Set your HuggingFace token permanently
setx HF_TOKEN "hf_xxxxxxxxxxxxxxxxxxxxxxxxxx"

# Restart PowerShell after this command
```

## 🚀 Usage

### Method 1: Quick Start with EXE (Coming Soon)

After building the diarization EXE:
```powershell
# Build the speaker-aware EXE
.\build_exe_speakers.bat

# Then just double-click:
Start_Recording_With_Speakers.exe
```

### Method 2: Command Line

#### Basic - Automatic Speaker Detection
```powershell
python -m transcriber record `
  --audio-device "Stereo Mix (Realtek(R) Audio)" `
  --diarize
```

#### Specify Number of Speakers (Recommended)
If you know exactly how many people are in the meeting:
```powershell
python -m transcriber record `
  --audio-device "Stereo Mix (Realtek(R) Audio)" `
  --diarize `
  --num-speakers 3
```

#### Specify Speaker Range
If you're not sure, give a range:
```powershell
python -m transcriber record `
  --audio-device "Stereo Mix (Realtek(R) Audio)" `
  --diarize `
  --min-speakers 2 `
  --max-speakers 5
```

#### Transcribe Existing Recording
Add speaker labels to an already-recorded file:
```powershell
python -m transcriber transcribe recordings\meeting-20251003-134447.mkv `
  --diarize `
  --min-speakers 2 `
  --max-speakers 4
```

## 📊 Output Format

You'll get **three files** with speaker labels:

### 1. Text File (.txt)
```
[SPEAKER_00]
Welcome everyone to today's stand-up meeting.

[SPEAKER_01]
Hi team. I completed the database migration yesterday.

[SPEAKER_02]
Great work! Did you run into any issues?
```

### 2. Subtitle File (.srt)
```
1
00:00:00,000 --> 00:00:03,500
[SPEAKER_00] Welcome everyone to today's stand-up meeting.

2
00:00:03,500 --> 00:00:07,200
[SPEAKER_01] Hi team. I completed the database migration yesterday.
```

### 3. JSON File (.json)
```json
{
  "text": "full transcript...",
  "language": "en",
  "segments": [
    {
      "start": 0.0,
      "end": 3.5,
      "text": "[SPEAKER_00] Welcome everyone...",
      "speaker": "SPEAKER_00"
    }
  ]
}
```

## ⚡ Performance Tips

### GPU Acceleration (Highly Recommended)

Diarization is **much faster** with a GPU:

1. **Check if you have NVIDIA GPU**:
   ```powershell
   nvidia-smi
   ```

2. **Install CUDA-enabled PyTorch**:
   ```powershell
   # For CUDA 11.8
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
   
   # For CUDA 12.1
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

3. **Speed Comparison**:
   - CPU: ~10-15 minutes for 1 hour recording
   - GPU: ~2-3 minutes for 1 hour recording

### Processing Time Expectations

Without GPU:
- 10-minute meeting: ~2-3 minutes
- 30-minute meeting: ~5-8 minutes
- 1-hour meeting: ~10-15 minutes

With GPU:
- 10-minute meeting: ~30-60 seconds
- 30-minute meeting: ~1-2 minutes
- 1-hour meeting: ~2-3 minutes

## 🎯 Best Practices

### For Best Accuracy

1. **Clear Audio**: Use Stereo Mix to capture system audio
2. **Specify Speaker Count**: If you know there are 4 people, use `--num-speakers 4`
3. **Minimize Noise**: Mute when not speaking in Teams
4. **Good Quality**: Use at least `--model-size base` for transcription

### Speaker Labels

- Speakers are labeled as `SPEAKER_00`, `SPEAKER_01`, etc.
- Labels are **consistent** throughout the recording
- `SPEAKER_00` is usually the first person to speak
- Labels don't indicate **who** the person is, just that they're different speakers

## 🔧 Troubleshooting

### "HuggingFace token required"
```
❌ HuggingFace token is required
```
**Solution**: Set your HF token (see setup above)
```powershell
setx HF_TOKEN "your-token-here"
```
Then restart PowerShell.

### "403 Authentication failed"
```
❌ Authentication failed
Please ensure you've accepted the user agreement
```
**Solution**: Visit https://huggingface.co/pyannote/speaker-diarization-3.1 and click "Agree and access repository"

### "pyannote.audio not installed"
```
❌ Speaker diarization requires pyannote.audio
```
**Solution**: Install diarization packages
```powershell
pip install -r requirements-diarization.txt
```

### Slow Processing
**Solution**: Install CUDA-enabled PyTorch for GPU acceleration (see Performance Tips above)

### Speaker Labels Not Accurate
**Possible causes:**
- Overlapping speech (multiple people talking at once)
- Very similar voices
- Poor audio quality
- Background noise

**Solutions:**
- Specify exact speaker count if known: `--num-speakers 3`
- Ensure clear audio capture (Stereo Mix configured correctly)
- Ask participants to avoid talking over each other

## 📚 Command Reference

### Record with Diarization
```powershell
python -m transcriber record `
  --audio-device "Stereo Mix (Realtek(R) Audio)" `
  --diarize `
  [--num-speakers N] `
  [--min-speakers N] `
  [--max-speakers N] `
  [--hf-token "hf_xxx"]
```

### Transcribe Existing File
```powershell
python -m transcriber transcribe recording.mkv `
  --diarize `
  [--num-speakers N] `
  [--min-speakers N] `
  [--max-speakers N] `
  [--hf-token "hf_xxx"]
```

### Parameters
- `--diarize`: Enable speaker diarization
- `--num-speakers N`: Exact number of speakers (mutually exclusive with min/max)
- `--min-speakers N`: Minimum expected speakers (default: auto-detect)
- `--max-speakers N`: Maximum expected speakers (default: auto-detect)
- `--hf-token "xxx"`: Override HF_TOKEN environment variable

## 🎓 Technical Details

This feature uses:
- **pyannote.audio 3.1**: State-of-the-art speaker diarization from CNRS (French National Center for Scientific Research)
- **Whisper**: OpenAI's speech recognition (faster-whisper implementation)
- **Timestamp Alignment**: Matches speaker segments with transcribed text

The diarization model:
- Trained on thousands of hours of multi-speaker audio
- Works across languages and accents
- Handles varying acoustics and recording conditions
- Uses deep neural networks for speaker embeddings

## 💡 Use Cases

Perfect for:
- ✅ **Team Meetings**: Identify who said what in stand-ups, planning sessions
- ✅ **Interviews**: Track interviewer vs. interviewee responses
- ✅ **Podcasts**: Separate host from guests
- ✅ **Training Sessions**: Distinguish trainer from participants
- ✅ **Client Calls**: Separate your team from client speakers
- ✅ **Panel Discussions**: Track multiple presenters

## 🔒 Privacy Note

- All processing is **100% local** on your computer
- HuggingFace token only downloads the model (one-time)
- No audio is sent to any cloud service
- Fully offline after initial model download (~50MB)
