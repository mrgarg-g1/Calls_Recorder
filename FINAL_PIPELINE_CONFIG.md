# Final Pipeline Configuration - Videos KEPT as Backup

## ✅ What You Get Now

### After Recording Stops:

```
recordings/
├── meeting-20251006-143022.mkv    ← 1.5 GB (VIDEO BACKUP - KEPT!)
└── meeting-20251006-143022.wav    ← 180 MB (AUDIO - FOR TRANSCRIPTION)
```

**Both files are kept!**
- ✅ **Video** = Full quality backup with screen recording
- ✅ **Audio** = Fast transcription with better models

## 🔄 What Happens Automatically

```
1. ⏺️  RECORD
   └─> Screen + Audio → meeting.mkv (1.5 GB)

2. ⏹️  STOP (Ctrl+C)
   └─> Video saved: meeting.mkv (1.5 GB)

3. 🔄 AUTO-CONVERT (10-30 seconds)
   └─> Extract audio → meeting.wav (180 MB)
   └─> Keep video as backup! ✓

4. 📝 TRANSCRIBE
   └─> Uses fast audio file
   └─> Can use better models (medium, large)
   └─> Video backup available for review
```

## 💡 Benefits

### Video Backup
- Full screen recording preserved
- Can review visual content anytime
- Share video if needed
- Peace of mind!

### Fast Transcription
- Small audio file = fast I/O
- Use `medium` or `large-v3` models
- Re-transcribe with different settings
- Experiment with models freely

### Best of Both Worlds
```powershell
# Watch the video
vlc recordings/meeting-20251006-143022.mkv

# Re-transcribe with different model (FAST!)
python -m transcriber transcribe recordings/meeting-20251006-143022.wav --model-size large-v3

# Add speaker labels later
python -m transcriber transcribe recordings/meeting-20251006-143022.wav --diarize
```

## 📊 File Sizes (2-Hour Meeting)

| File | Size | Purpose |
|------|------|---------|
| **meeting.mkv** | 1.5 GB | **Video backup (screen + audio)** |
| **meeting.wav** | 180 MB | **Audio for transcription** |
| **meeting.txt** | 50 KB | Plain text transcript |
| **meeting.json** | 100 KB | JSON with timestamps |
| **meeting.srt** | 80 KB | Subtitle file |
| **TOTAL** | **~1.68 GB** | Everything kept! |

## 🎯 Your Current Setup

**What changed from your request:**
- ✅ Video → Audio conversion: **AUTOMATIC**
- ✅ Video deletion: **DISABLED** (kept as backup)
- ✅ Fast transcription: **ENABLED** (uses audio file)
- ✅ Better models: **FEASIBLE** (medium, large-v3)

**Result:**
- Video backup preserved ✓
- Fast transcription ✓
- Better model quality ✓
- Re-transcribe anytime ✓

## 🚀 Usage

### Recording (Same as Before)
```powershell
# Double-click Start-Recording.bat, or:
python -m transcriber record

# With better model:
python -m transcriber record --model-size medium

# With speakers:
python -m transcriber record --model-size medium --diarize
```

**After recording:**
- ✅ Video saved: recordings/meeting.mkv (backup)
- ✅ Audio extracted: recordings/meeting.wav (transcription)
- ✅ Transcripts: outputs/meeting.txt, .json, .srt

### Manual Cleanup (Optional)

If you want to delete old videos later:
```powershell
# Delete specific video after verifying transcript
Remove-Item recordings/meeting-20251006-143022.mkv

# Or delete all videos (keep audio + transcripts)
Remove-Item recordings/*.mkv

# Or use --delete-source during transcription
python -m transcriber transcribe recordings/old-meeting.mkv --delete-source
```

## 📝 Summary

**Your pipeline now:**
1. Records screen + audio to video
2. Converts to audio automatically (10-30 sec)
3. **KEEPS both video (backup) and audio (transcription)**
4. Transcribes from fast audio file
5. Enables better models (medium, large-v3)
6. You have full backup + fast processing!

**No automatic deletion - you control when to delete videos!** ✓
