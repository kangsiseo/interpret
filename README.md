# 🏛️ Museum Translator (미술관 통역기)

미술관을 방문하는 외국인 관광객을 위한 다국어 통역 서비스입니다. 자주 묻는 질문에 대한 프레이즈북과 자유 번역 기능을 제공하며, 음성 출력도 지원합니다.

## ✨ 주요 기능

### 🌐 다국어 지원
- **한국어** (ko)
- **영어** (en) 
- **중국어** (zh-CN)
- **일본어** (ja)
- **아랍어** (ar)

### 📚 프레이즈북 (자주 묻는 질문)
- 관람 시간 안내
- 티켓 가격 정보
- 화장실 위치
- 카페 및 기념품점 안내
- 사진 촬영 규정
- 가이드 투어 정보
- 비상시 연락처
- 감사 인사

### 🔄 자유 번역
- Google Translate API를 활용한 실시간 번역
- 모든 지원 언어 간 번역 가능

### 🔊 음성 출력
- 텍스트를 음성으로 변환
- 각 언어별 자연스러운 발음
- 프레이즈북 항목별 음성 재생

### 📱 QR 코드 친화적
- 모바일 기기에서 쉽게 접근 가능
- 반응형 웹 인터페이스

## 🚀 설치 및 실행

### 1. 의존성 설치
```bash
pip install -r requirements.txt
```

### 2. 서버 실행
```bash
python integrated_translator.py
```

### 3. 웹 브라우저에서 접속
```
http://localhost:5000
```

## 📡 API 엔드포인트

### 웹 인터페이스
- `GET /` - 메인 웹 페이지

### 번역 API
- `POST /translate` - 자유 번역
  ```json
  {
    "text": "번역할 텍스트",
    "target": "en"
  }
  ```

### 프레이즈북 API
- `GET /phrase/{lang_code}` - 모든 프레이즈 가져오기
- `GET /phrase/{lang_code}/{phrase_key}` - 특정 프레이즈 가져오기

### 음성 API
- `POST /audio` - 텍스트를 음성으로 변환
  ```json
  {
    "text": "음성으로 변환할 텍스트",
    "lang": "ko"
  }
  ```
- `GET /phrase/{lang_code}/{phrase_key}/audio` - 프레이즈 음성 재생

### 상태 확인
- `GET /health` - 서비스 상태 확인

## 🎯 사용 예시

### 1. 웹 인터페이스 사용
1. 브라우저에서 `http://localhost:5000` 접속
2. "자유 번역" 섹션에서 텍스트 입력 및 번역
3. "자주 묻는 질문" 섹션에서 필요한 정보 확인
4. 🔊 버튼을 클릭하여 음성으로 듣기

### 2. API 직접 사용
```bash
# 번역 요청
curl -X POST http://localhost:5000/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "안녕하세요", "target": "en"}'

# 프레이즈 가져오기
curl http://localhost:5000/phrase/en

# 음성 생성
curl -X POST http://localhost:5000/audio \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello", "lang": "en"}' \
  --output audio.mp3
```

## 🏗️ 프로젝트 구조

```
museum-translator/
├── integrated_translator.py  # 메인 애플리케이션
├── requirements.txt          # Python 의존성
├── README.md                # 프로젝트 문서
└── .gitignore              # Git 무시 파일
```

## 🔧 기술 스택

- **Backend**: Flask (Python)
- **Translation**: Google Translate API
- **Text-to-Speech**: Google Text-to-Speech (gTTS)
- **Frontend**: HTML5, CSS3, JavaScript
- **UI**: 반응형 디자인, 모던 CSS

## 🌟 특징

- **실시간 번역**: Google Translate API를 통한 정확한 번역
- **음성 지원**: 모든 언어의 자연스러운 음성 출력
- **사용자 친화적**: 직관적인 웹 인터페이스
- **모바일 최적화**: QR 코드로 쉽게 접근 가능
- **확장 가능**: 새로운 언어와 프레이즈 쉽게 추가 가능

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. 이 저장소를 포크합니다
2. 새로운 기능 브랜치를 생성합니다 (`git checkout -b feature/AmazingFeature`)
3. 변경사항을 커밋합니다 (`git commit -m 'Add some AmazingFeature'`)
4. 브랜치에 푸시합니다 (`git push origin feature/AmazingFeature`)
5. Pull Request를 생성합니다

## 📞 지원

문제가 있거나 제안사항이 있으시면 이슈를 생성해 주세요.

---

**Made with ❤️ for museum visitors around the world** 