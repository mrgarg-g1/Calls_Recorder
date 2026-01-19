# Teams Meeting Transcriber - Complete Guide# Teams Transcriber



**Record and transcribe Teams meetings offline - 100% free, no cloud, no cost.**Record and transcribe Teams meetings - **100% offline, zero cost**.



---## 🚀 Quick Start



## 🚀 Quick Start (Simple)```batch

Start-Recording.bat

### 1. Double-Click to Record```

```batch

Start-Recording.batDouble-click the BAT file. Press **Ctrl+C** when done. Check **outputs/** for transcript.

```

- Records screen + audio (auto-detects EPOS headphones or Stereo Mix)## ⚠️ CRITICAL - Before First Use

- Press **Ctrl+C** to stop

- Auto-transcribes to **outputs/** folder**Set Stereo Mix as Default Device** (or you'll get NO AUDIO):

- Video + audio saved to **recordings/**

```powershell

### 2. With Speaker Identificationmmsys.cpl

```batch```

Start-Recording-With-Speakers.bat

```1. Click **"Recording" tab**

- Everything above PLUS speaker labels: [SPEAKER_00], [SPEAKER_01], etc.2. Right-click → **"Show Disabled Devices"**

- Requires HuggingFace account (free) - see setup below3. Right-click **"Stereo Mix"** → **"Enable"**

4. Right-click **"Stereo Mix"** → **"Set as Default Device"** ✅

---5. Should see **GREEN checkmark** on Stereo Mix



## 📋 What You Get**Test first** (don't waste 2 hours!):

```powershell

After recording, you'll have:python -m transcriber record --duration 10

```

```

recordings/Play music, then check if it was transcribed.

├── meeting-20251006-143022.mkv    # Video backup (1.5 GB)

└── meeting-20251006-143022.wav    # Audio for re-transcription (180 MB)## 📋 Files You Need



outputs/| File | Purpose |

├── meeting-20251006-143022.txt    # Plain text transcript|------|---------|

├── meeting-20251006-143022.json   # With timestamps| `Start-Recording.bat` | Double-click this to record |

└── meeting-20251006-143022.srt    # Subtitle format| `README.md` | This file |

```| `AUDIO_FIX_CRITICAL.md` | If you get no audio, read this! |

| `commands.txt` | All CLI commands |

---

## 🎯 Advanced: Speaker Identification

## ⚙️ First-Time Setup

Want to know **who said what**? (e.g., [SPEAKER_00], [SPEAKER_01])

### Install Dependencies

```powershell```powershell

# Basic transcription# 1. Install packages

pip install -r requirements.txtpip install -r requirements-diarization.txt



# Speaker identification (optional)# 2. Get free HuggingFace token

pip install -r requirements-diarization.txt# Sign up: https://huggingface.co/join

```# Accept: https://huggingface.co/pyannote/speaker-diarization-3.1

# Token: https://huggingface.co/settings/tokens

### Set FFmpeg Path (One-Time)

```powershell# 3. Set token

setx TRANSCRIBER_FFMPEG "C:\Users\SYR00657\ffmpeg\ffmpeg-2025-10-01-git-1a02412170-essentials_build\bin\ffmpeg.exe"setx HF_TOKEN "hf_your_token_here"

```

# 4. Use it

### Audio Device Setuppython -m transcriber record --diarize --num-speakers 3

```

**Auto-detection (Default):**

- Automatically uses EPOS PC 8 USB headphones if connectedSee `SPEAKER_DIARIZATION.md` for details.

- Falls back to Stereo Mix for system audio

- No configuration needed!## 💻 CLI Commands



**Manual Check:**```powershell

```powershell# Record (defaults to Stereo Mix)

python -m transcriber devicespython -m transcriber record

```

# Record 30 minutes then auto-stop

---python -m transcriber record --duration 1800



## 🎯 Speaker Diarization Setup (Optional)# Transcribe existing file

python -m transcriber transcribe recording.mkv

To identify different speakers ([SPEAKER_00], [SPEAKER_01]):

# With speaker identification

### 1. Get HuggingFace Token (Free)python -m transcriber transcribe recording.mkv --diarize --num-speakers 3

1. Create account: https://huggingface.co/join

2. Get token: https://huggingface.co/settings/tokens# List audio devices

3. Set environment variable:python -m transcriber devices

```powershell```

setx HF_TOKEN "your-token-here"

```See `commands.txt` for all options.



### 2. Accept Model Licenses (One-Time)## 🔧 Troubleshooting

Click "Agree and access repository" on each page:

1. https://huggingface.co/pyannote/speaker-diarization-3.1### No audio in recording

2. https://huggingface.co/pyannote/speaker-diarization-community-11. **Is Stereo Mix enabled?** (See setup above)

3. https://huggingface.co/pyannote/segmentation-3.02. **Is it set as DEFAULT?** (Must have green checkmark!)

3. **Test:** Play music → green bars should move in Stereo Mix

### 3. Done!

```powershell### "Stereo Mix not found"

python -m transcriber record --diarize- **Fix:** `mmsys.cpl` → Recording → Right-click empty area → "Show Disabled Devices"

```

### Recording but no sound

---- **You forgot to set Stereo Mix as default!**

- **Read:** `AUDIO_FIX_CRITICAL.md`

## 📝 Common Commands

## 🎓 What It Does

### Recording

- ✅ Records screen + system audio (Teams participants, music, browser)

```powershell- ✅ Auto-transcribes when stopped

# Basic recording (auto-transcribe)- ✅ Saves video (.mkv) and transcripts (.txt, .srt, .json)

python -m transcriber record- ✅ 100% offline (no cloud, fully private)

- ✅ Optional speaker identification

# With speaker identification

python -m transcriber record --diarize## 📁 Output



# With better model```

python -m transcriber record --model-size mediumrecordings/meeting-20251003-143022.mkv  ← Video

outputs/meeting-20251003-143022.txt     ← Transcript

# Record for 30 minutes then auto-stopoutputs/meeting-20251003-143022.srt     ← Subtitles

python -m transcriber record --duration 1800outputs/meeting-20251003-143022.json    ← JSON data

```

# Skip auto-transcription (transcribe later)

python -m transcriber record --no-auto-transcribe---

```

**Built with:** OpenAI Whisper • FFmpeg • Python  

### Transcription**Privacy:** 100% local, no cloud, no telemetry


```powershell
# Transcribe existing video/audio
python -m transcriber transcribe recordings/meeting.mkv

# With speaker identification
python -m transcriber transcribe recordings/meeting.mkv --diarize

# Use better model (slower but more accurate)
python -m transcriber transcribe recordings/meeting.mkv --model-size medium

# For 2x speed videos (recorded at 2x playback)
python -m transcriber transcribe recording.mkv --playback-speed 2.0

# Delete source file after successful transcription
python -m transcriber transcribe recording.mkv --delete-source
```

### Batch Processing

```powershell
# Transcribe entire folder
python -m transcriber batch recordings/

# With specific file type
python -m transcriber batch recordings/ --pattern "*.mkv"

# Use faster model for multiple files
python -m transcriber batch recordings/ --model-size tiny

# With speaker identification
python -m transcriber batch recordings/ --diarize
```

### Check Devices

```powershell
# List all available audio/video devices
python -m transcriber devices
```

---

## 🎬 Model Selection Guide

For **2-hour meetings**, choose based on your needs:

| Model | Time | Accuracy | Best For |
|-------|------|----------|----------|
| **tiny** | 15-20 min | 85-90% | Quick daily meetings |
| **base** | 25-35 min | 90-93% | Standard meetings ⭐ |
| **small** | 45-60 min | 93-95% | Important meetings (default) |
| **medium** | 2-3 hours | 95-97% | Critical meetings |
| **large-v3** | 4-6 hours | 97-98% | Maximum accuracy |

**Recommended:** Use `base` or `medium` for best balance.

```powershell
# Example with medium model
python -m transcriber record --model-size medium
```

---

## ⚡ Optimization Features

### Automatic Video → Audio Conversion
After recording stops, the system automatically:
1. Converts video to audio (10-30 seconds)
2. Keeps both video (backup) and audio (transcription)
3. Transcribes from small audio file (faster I/O)
4. Enables better models without slowdown

**Benefits:**
- Use `medium` or `large-v3` models efficiently
- Re-transcribe anytime with different settings
- Fast I/O from 180 MB audio vs 1.5 GB video

### Re-Transcription
```powershell
# Original recording with 'small' model
python -m transcriber record

# Later, re-transcribe with better model (FAST!)
python -m transcriber transcribe recordings/meeting.wav --model-size medium

# Or add speaker labels
python -m transcriber transcribe recordings/meeting.wav --diarize
```

---

## 🔧 Advanced Usage

### Playback Speed Correction
For videos recorded at 2x/1.5x speed:

```powershell
# 2x speed video → slow to 1x for accurate transcription
python -m transcriber transcribe recording.mkv --playback-speed 2.0

# 1.5x speed video
python -m transcriber transcribe recording.mkv --playback-speed 1.5
```

### Speaker Count Options
```powershell
# Auto-detect speakers
python -m transcriber record --diarize

# Known number of speakers (most accurate)
python -m transcriber record --diarize --num-speakers 3

# Range of speakers expected
python -m transcriber record --diarize --min-speakers 2 --max-speakers 5
```

### Manual Audio Device Selection
```powershell
# Use specific device
python -m transcriber record --audio-device "Stereo Mix (Realtek(R) Audio)"

# Use EPOS headphones
python -m transcriber record --audio-device "Microphone (EPOS PC 8 USB)"
```

---

## 🗂️ File Management

### Keep Videos as Backup (Default)
Both video and audio files are kept:
```
recordings/
├── meeting.mkv    # 1.5 GB video backup
└── meeting.wav    # 180 MB audio for transcription
```

### Delete Videos Manually (Optional)
```powershell
# Delete specific video after verifying transcript
Remove-Item recordings/meeting-20251006-143022.mkv

# Delete all videos (keep audio + transcripts)
Remove-Item recordings/*.mkv
```

### Delete During Transcription (Optional)
```powershell
# Delete source after successful transcription
python -m transcriber transcribe recording.mkv --delete-source

# Batch delete
python -m transcriber batch recordings/ --delete-source
```

---

## 📊 Output Formats

### TXT (Plain Text)
```
[SPEAKER_00] Welcome to the meeting.
[SPEAKER_01] Thanks for having me.
```

### JSON (With Timestamps)
```json
{
  "segments": [
    {
      "start": 0.0,
      "end": 3.5,
      "text": "Welcome to the meeting.",
      "speaker": "SPEAKER_00"
    }
  ]
}
```

### SRT (Subtitles)
```
1
00:00:00,000 --> 00:00:03,500
[SPEAKER_00] Welcome to the meeting.

2
00:00:03,500 --> 00:00:05,200
[SPEAKER_01] Thanks for having me.
```

---

## 🐛 Troubleshooting

### No Audio in Recording
1. **Enable Stereo Mix:**
   ```powershell
   mmsys.cpl
   # Recording tab → Show Disabled Devices → Enable Stereo Mix → Set as Default
   ```

2. **Test first:**
   ```powershell
   python -m transcriber record --duration 10
   # Play music during recording, check if transcribed
   ```

### Speaker Diarization Errors
1. **Accept all 3 licenses:**
   - pyannote/speaker-diarization-3.1
   - pyannote/speaker-diarization-community-1
   - pyannote/segmentation-3.0

2. **Set HuggingFace token:**
   ```powershell
   setx HF_TOKEN "your-token-here"
   ```

3. **Check package versions:**
   ```powershell
   pip show pyannote.audio
   # Should be 3.3.2
   ```

### Slow Processing
Use faster models:
```powershell
# Fastest
python -m transcriber record --model-size tiny

# Balanced
python -m transcriber record --model-size base
```

---

## 📚 Additional Documentation

- **commands.txt** - All available commands with examples
- **SPEAKER_DIARIZATION.md** - Detailed speaker setup guide
- **FINAL_PIPELINE_CONFIG.md** - Technical pipeline details

---

## 💡 Pro Tips

1. **Use `medium` model** - Best quality/speed balance for important meetings
2. **Test recordings first** - 10-second test before 2-hour meeting
3. **Keep videos as backup** - Full screen recording preserved
4. **Re-transcribe from audio** - Fast experiments with different models
5. **Speaker identification** - Only use when you need it (slower)

---

**Your complete offline Teams transcription toolkit! 🚀**
