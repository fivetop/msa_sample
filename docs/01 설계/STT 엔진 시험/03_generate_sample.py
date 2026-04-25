"""
테스트용 음성 파일 생성 (TTS)
- Windows 내장 TTS 또는 gTTS 사용
- 의회 회의 발언 샘플 텍스트로 WAV 생성
"""

import os
import sys

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "samples")
os.makedirs(SAMPLES_DIR, exist_ok=True)

# 의회 회의 샘플 텍스트
SAMPLE_TEXTS = [
    "의장 이금선입니다. 제295회 대전광역시의회 임시회 제1차 본회의를 개의하겠습니다.",
    "존경하는 의장님 그리고 동료 의원 여러분, 농식품 바우처의 사용처 선정평가 항목 개선을 촉구하는 건의안을 발의합니다.",
    "본 안건에 대해 찬성하시는 의원께서는 투표 버튼을 눌러주시기 바랍니다.",
]


def generate_with_gtts():
    """gTTS로 음성 생성"""
    from gtts import gTTS
    
    for i, text in enumerate(SAMPLE_TEXTS):
        mp3_path = os.path.join(SAMPLES_DIR, f"sample_{i+1:02d}.mp3")
        wav_path = os.path.join(SAMPLES_DIR, f"sample_{i+1:02d}.wav")
        
        print(f"[INFO] 생성 중 ({i+1}/{len(SAMPLE_TEXTS)}): {text[:30]}...")
        tts = gTTS(text=text, lang='ko')
        tts.save(mp3_path)
        
        # mp3 -> wav 변환 (ffmpeg 있으면)
        try:
            os.system(f'ffmpeg -y -i "{mp3_path}" -ar 16000 -ac 1 "{wav_path}" -loglevel quiet')
            if os.path.exists(wav_path):
                os.remove(mp3_path)
                print(f"  ✅ {wav_path}")
            else:
                print(f"  ✅ {mp3_path} (WAV 변환 실패, MP3로 유지)")
        except:
            print(f"  ✅ {mp3_path} (ffmpeg 없음, MP3로 유지)")
    
    print(f"\n[완료] {len(SAMPLE_TEXTS)}개 샘플 생성됨 → {SAMPLES_DIR}")


def generate_with_pyttsx3():
    """pyttsx3(오프라인 TTS)로 음성 생성"""
    import pyttsx3
    import wave
    
    engine = pyttsx3.init()
    # 한국어 음성 찾기
    voices = engine.getProperty('voices')
    for v in voices:
        if 'korean' in v.name.lower() or 'ko' in v.id.lower():
            engine.setProperty('voice', v.id)
            break
    
    engine.setProperty('rate', 150)
    
    for i, text in enumerate(SAMPLE_TEXTS):
        wav_path = os.path.join(SAMPLES_DIR, f"sample_{i+1:02d}.wav")
        print(f"[INFO] 생성 중 ({i+1}/{len(SAMPLE_TEXTS)}): {text[:30]}...")
        engine.save_to_file(text, wav_path)
    
    engine.runAndWait()
    print(f"\n[완료] {len(SAMPLE_TEXTS)}개 샘플 생성됨 → {SAMPLES_DIR}")


if __name__ == "__main__":
    # gTTS 시도 → 실패 시 pyttsx3
    try:
        from gtts import gTTS
        print("[INFO] gTTS 사용")
        generate_with_gtts()
    except ImportError:
        try:
            import pyttsx3
            print("[INFO] pyttsx3 사용 (오프라인)")
            generate_with_pyttsx3()
        except ImportError:
            print("[ERROR] TTS 라이브러리가 없습니다.")
            print("  설치 옵션:")
            print("  1. pip install gTTS      (온라인, 구글 TTS)")
            print("  2. pip install pyttsx3   (오프라인, 시스템 TTS)")
            sys.exit(1)
