# video-audio-to-text

## 项目介绍
本项目旨在将视频和音频内容转换为文本，提供便捷的文字化服务。

## 技术栈
- Ffmpeg视频转换为音频: ffmpeg_mp4_to_wav_all_dir.bat
- whisper_timestamped 依赖whisper ASR model将音频转换为文本: audio_to_text.py
- 从json提取纯文本: json_to_text.py

## 使用方法
1. 将视频全部放到/path/to/mp4files文件夹下
2. 运行: 
```powershell
ffmpeg_mp4_to_wav_all_dir.bat /path/to/mp4files
```
3. 运行: 
```powershell
python audio_to_text.py /path/to/mp4files/wav
```
4. 运行: 
```powershell
python json_to_text.py /path/to/mp4files/wav/json
```
## 总的方法
直接执行下面的bat pipeline
```powershell
video_to_text.bat /path/to/mp4files
```
