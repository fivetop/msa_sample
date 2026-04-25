"""
OpenAI Whisper 음성인식(STT) 테스트 스크립트
=============================================
사전 준비:
  pip install openai-whisper
  (ffmpeg 설치 필요: https://ffmpeg.org/)

사용법:
  python 02_test_whisper.py --audio samples/sample_01.wav
  python 02_test_whisper.py --audio samples/sample_01.wav --model medium

모델 크기:
  tiny   - 가장 빠름, 정확도 낮음 (~1GB VRAM)
  base   - 빠름 (~1GB VRAM)
  small  - 균형 (~2GB VRAM)
  medium - 정확 (~5GB VRAM)
  large  - 최고 정확도 (~10GB VRAM)
"""

import time
import argparse
import json
import os
import sys


def check_whisper():
    """Whisper 설치 여부 확인"""
    try:
        import whisper
        return True
    except ImportError:
        return False


def recognize_speech(audio_path: str, model_name: str = "base") -> dict:
    """Whisper로 음성인식 수행"""
    import whisper
    
    if not os.path.exists(audio_path):
        return {"error": f"파일을 찾을 수 없습니다: {audio_path}"}
    
    file_size = os.path.getsize(audio_path)
    print(f"[INFO] 음성 파일: {audio_path} ({file_size:,} bytes)")
    print(f"[INFO] 모델: {model_name} (첫 실행 시 모델 다운로드 필요)")
    
    # 1. 모델 로드
    print(f"[INFO] Whisper 모델 로딩 중...")
    load_start = time.time()
    model = whisper.load_model(model_name)
    load_time = time.time() - load_start
    print(f"[INFO] 모델 로드 완료 ({load_time:.1f}초)")
    
    # 2. 음성인식 수행
    print(f"[INFO] 음성인식 중...")
    start_time = time.time()
    result = model.transcribe(audio_path, language="ko")
    elapsed = time.time() - start_time
    
    # 3. 결과 구성
    output = {
        "engine": f"OpenAI Whisper ({model_name})",
        "model": model_name,
        "model_load_seconds": round(load_time, 2),
        "elapsed_seconds": round(elapsed, 2),
        "audio_file": audio_path,
        "audio_size_bytes": file_size,
        "recognized_text": result["text"].strip(),
        "language": result.get("language", "ko"),
        "segments": [
            {
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"].strip()
            }
            for seg in result.get("segments", [])
        ],
        "success": True
    }
    
    return output


def print_result(result: dict):
    """결과 출력"""
    print("\n" + "=" * 60)
    print(f"  Whisper 음성인식 테스트 결과")
    print("=" * 60)
    print(f"  엔진       : {result.get('engine', '-')}")
    print(f"  성공 여부   : {'✅ 성공' if result.get('success') else '❌ 실패'}")
    print(f"  모델 로드   : {result.get('model_load_seconds', '-')}초")
    print(f"  처리 시간   : {result.get('elapsed_seconds', '-')}초")
    print(f"  음성 파일   : {result.get('audio_file', '-')}")
    print(f"  감지 언어   : {result.get('language', '-')}")
    
    if result.get("success"):
        print(f"\n  📝 인식 결과:")
        print(f"  {result.get('recognized_text', '')}")
        
        segments = result.get("segments", [])
        if segments:
            print(f"\n  📋 세그먼트 ({len(segments)}개):")
            for seg in segments:
                print(f"  [{seg['start']:.1f}s ~ {seg['end']:.1f}s] {seg['text']}")
    else:
        print(f"\n  ⚠️ 오류: {result.get('error', '알 수 없는 오류')}")
    
    print("=" * 60)
    
    output_file = "whisper_result.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[INFO] 결과가 {output_file}에 저장되었습니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Whisper 음성인식 테스트")
    parser.add_argument("--audio", required=True, help="음성 파일 경로")
    parser.add_argument("--model", default="base", 
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper 모델 크기 (기본: base)")
    
    args = parser.parse_args()
    
    if not check_whisper():
        print("[ERROR] Whisper가 설치되지 않았습니다.")
        print("[INFO] 설치: pip install openai-whisper")
        print("[INFO] ffmpeg도 필요합니다: https://ffmpeg.org/")
        sys.exit(1)
    
    result = recognize_speech(args.audio, args.model)
    print_result(result)
