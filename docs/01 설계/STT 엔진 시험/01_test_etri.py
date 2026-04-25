"""
ETRI 기술체험 플랫폼 (e-PreTX) 음성인식(STT) 테스트 스크립트
===========================================================
사전 준비:
  1. https://epretx.etri.re.kr/ 에서 회원가입
  2. MyPage에서 Access Key 확인
  
사용법:
  python 01_test_etri.py --api-key YOUR_KEY --audio samples/sample_01.wav
  
참고:
  - API Endpoint: http://epretx.etri.re.kr:8000/api/WiseASR_Recognition
  - 음성 포맷: 16kHz WAV
  - 일일 한도: 1,000건 / 건당 최대 20초
"""

import json
import base64
import time
import argparse
import os

try:
    import urllib3
    urllib3.disable_warnings()
except ImportError:
    print("[ERROR] urllib3이 필요합니다: pip install urllib3")
    exit(1)


ETRI_API_URL = "http://epretx.etri.re.kr:8000/api/WiseASR_Recognition"


def recognize_speech(api_key: str, audio_path: str, language: str = "korean") -> dict:
    """e-PreTX API로 음성인식 수행"""
    
    # 1. 파일 읽기 + Base64 인코딩
    if not os.path.exists(audio_path):
        return {"error": f"파일을 찾을 수 없습니다: {audio_path}"}
    
    file_size = os.path.getsize(audio_path)
    print(f"[INFO] 음성 파일: {audio_path} ({file_size:,} bytes)")
    
    with open(audio_path, "rb") as f:
        audio_contents = base64.b64encode(f.read()).decode("utf-8")
    
    # 2. 요청 데이터 구성 (e-PreTX 규격: access_key 제외, request_id 추가)
    request_json = {
        "request_id": "reserved field",
        "argument": {
            "language_code": language,
            "audio": audio_contents
        }
    }
    
    # 3. API 호출
    print(f"[INFO] e-PreTX API 호출 중... ({ETRI_API_URL})")
    start_time = time.time()
    
    http = urllib3.PoolManager()
    response = http.request(
        "POST",
        ETRI_API_URL,
        headers={
            "Content-Type": "application/json; charset=UTF-8",
            "Authorization": api_key  # e-PreTX는 헤더에 키를 넣음
        },
        body=json.dumps(request_json)
    )
    
    elapsed = time.time() - start_time
    
    # 4. 결과 파싱
    result = {
        "engine": "ETRI e-PreTX (WiseASR)",
        "status_code": response.status,
        "elapsed_seconds": round(elapsed, 2),
        "audio_file": audio_path,
        "audio_size_bytes": file_size,
    }
    
    if response.status == 200:
        data = json.loads(response.data.decode("utf-8", errors="ignore"))
        result["recognized_text"] = data.get("return_object", {}).get("recognized", "")
        result["success"] = True
    else:
        result["error"] = response.data.decode("utf-8", errors="ignore")
        result["success"] = False
    
    return result


def print_result(result: dict):
    """결과 출력"""
    print("\n" + "=" * 60)
    print(f"  ETRI 음성인식 테스트 결과")
    print("=" * 60)
    print(f"  엔진       : {result.get('engine', '-')}")
    print(f"  상태 코드   : {result.get('status_code', '-')}")
    print(f"  성공 여부   : {'✅ 성공' if result.get('success') else '❌ 실패'}")
    print(f"  처리 시간   : {result.get('elapsed_seconds', '-')}초")
    print(f"  음성 파일   : {result.get('audio_file', '-')}")
    print(f"  파일 크기   : {result.get('audio_size_bytes', 0):,} bytes")
    
    if result.get("success"):
        print(f"\n  📝 인식 결과:")
        print(f"  {result.get('recognized_text', '')}")
    else:
        print(f"\n  ⚠️ 오류:")
        print(f"  {result.get('error', '알 수 없는 오류')}")
    
    print("=" * 60)
    
    # JSON으로도 저장
    output_file = "etri_result.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[INFO] 결과가 {output_file}에 저장되었습니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ETRI 음성인식 API 테스트")
    parser.add_argument("--api-key", required=True, help="ETRI API Key")
    parser.add_argument("--audio", required=True, help="음성 파일 경로 (WAV, 16kHz)")
    parser.add_argument("--language", default="korean", help="언어 코드 (기본: korean)")
    
    args = parser.parse_args()
    
    result = recognize_speech(args.api_key, args.audio, args.language)
    print_result(result)
