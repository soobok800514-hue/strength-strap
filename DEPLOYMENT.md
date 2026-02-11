# 🚀 버클 스트랩 강도 검토 시스템 - 배포 가이드

이 가이드는 Streamlit Cloud를 통해 애플리케이션을 무료로 공개 웹사이트로 배포하는 방법을 설명합니다.

## 📋 사전 준비

1. **GitHub 계정** (https://github.com)
2. **Streamlit Cloud 계정** (https://streamlit.io/cloud)
   - GitHub 계정으로 로그인 가능

## 🔧 1단계: GitHub 저장소 생성 및 코드 업로드

### 1-1. GitHub에서 새 저장소 생성

1. GitHub 로그인 후 https://github.com/new 접속
2. 저장소 설정:
   - **Repository name**: `buckle-strength-analyzer` (원하는 이름)
   - **Description**: `버클 스트랩 강도 검토 시스템 - Buckle Strap Strength Analysis Tool`
   - **Public** 선택 (공개 배포용)
   - ❌ "Add a README file" 체크 해제 (이미 파일 있음)
3. **Create repository** 클릭

### 1-2. 로컬 코드를 GitHub에 푸시

저장소 생성 후 나오는 명령어를 사용하거나 아래 명령어 실행:

```bash
cd c:\Users\kimsoobok\strength

# Git 저장소가 초기화되지 않았다면
git init

# 모든 파일 추가
git add .

# 첫 커밋
git commit -m "Initial commit: Buckle Strap Strength Analyzer"

# GitHub 저장소 연결 (본인의 GitHub username으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/buckle-strength-analyzer.git

# 코드 푸시
git branch -M main
git push -u origin main
```

**주의**: `YOUR_USERNAME`을 실제 GitHub 사용자명으로 변경하세요!

## ☁️ 2단계: Streamlit Cloud 배포

### 2-1. Streamlit Cloud 로그인

1. https://streamlit.io/cloud 접속
2. **Sign up** 또는 **Sign in with GitHub** 클릭
3. GitHub 계정으로 로그인
4. 필요시 Streamlit Cloud의 GitHub 접근 권한 승인

### 2-2. 새 앱 배포

1. Streamlit Cloud 대시보드에서 **New app** 클릭
2. 배포 설정:
   - **Repository**: `YOUR_USERNAME/buckle-strength-analyzer` 선택
   - **Branch**: `main`
   - **Main file path**: `buckle_strength_analyzer.py`
   - **App URL** (선택사항): 원하는 URL 입력 (예: `buckle-analyzer`)
3. **Deploy!** 클릭

### 2-3. 배포 완료 대기

- 배포 과정이 자동으로 진행됩니다 (약 2-5분 소요)
- 화면에서 실시간 로그를 확인할 수 있습니다
- 배포 완료 시 자동으로 앱이 열립니다

## 🌐 3단계: 공개 URL 확인

배포가 완료되면 다음과 같은 형식의 URL을 받게 됩니다:

```
https://YOUR_APP_NAME.streamlit.app
```

또는

```
https://YOUR_USERNAME-buckle-strength-analyzer-XXXXX.streamlit.app
```

이 URL을 누구와도 공유할 수 있습니다! 🎉

## 🔄 4단계: 코드 업데이트 및 재배포

코드를 수정한 후 다시 배포하려면:

```bash
cd c:\Users\kimsoobok\strength

# 변경사항 확인
git status

# 변경된 파일 추가
git add .

# 커밋
git commit -m "업데이트 내용 설명"

# GitHub에 푸시
git push
```

**자동 재배포**: GitHub에 푸시하면 Streamlit Cloud가 자동으로 감지하여 앱을 재배포합니다!

## ⚙️ Streamlit Cloud 앱 관리

### 앱 설정 변경

Streamlit Cloud 대시보드에서 앱을 클릭하면:
- **Settings**: URL 변경, 환경 변수 설정
- **Logs**: 실시간 로그 확인
- **Reboot**: 앱 재시작
- **Delete**: 앱 삭제

### 환경 변수 설정 (필요시)

1. 앱 대시보드 → **Settings** → **Secrets**
2. TOML 형식으로 비밀 정보 입력:

```toml
# 예시 (현재 앱은 필요 없음)
[database]
username = "admin"
password = "secret123"
```

## 📊 무료 플랜 제한사항

Streamlit Cloud 무료 플랜:
- ✅ **무제한 공개 앱**
- ✅ **1GB 메모리**
- ✅ **1 CPU 코어**
- ✅ **자동 재배포**
- ✅ **커스텀 도메인 연결 가능**
- ⚠️ 앱이 일정 시간 사용되지 않으면 슬리핑 모드 (첫 접속 시 10초 정도 로딩)

## 🔧 문제 해결

### 배포 실패 시

1. **requirements.txt 확인**
   ```bash
   cat requirements.txt
   ```
   모든 필수 패키지가 포함되어 있는지 확인

2. **Python 버전 지정**
   필요시 `.python-version` 파일 생성:
   ```bash
   echo "3.11" > .python-version
   git add .python-version
   git commit -m "Add Python version"
   git push
   ```

3. **로그 확인**
   Streamlit Cloud 대시보드에서 **Logs** 탭을 확인하여 에러 메시지 확인

### 앱이 느리게 실행될 때

- 첫 방문 시 슬리핑 모드에서 깨어나는 중 (정상)
- 지속적으로 느리면 Streamlit Cloud 대시보드에서 **Reboot** 시도

### GitHub 푸시 오류

인증 오류 발생 시:

```bash
# Personal Access Token 사용
# GitHub → Settings → Developer settings → Personal access tokens 생성
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/buckle-strength-analyzer.git
```

## 🎯 추가 기능

### 커스텀 도메인 연결

1. 도메인 구매 (예: `buckle-analyzer.com`)
2. Streamlit Cloud 앱 설정 → **Settings** → **Custom domain**
3. DNS 레코드 설정 (안내에 따름)

### 분석 추적

Google Analytics 등을 추가하려면 `buckle_strength_analyzer.py`에 코드 추가:

```python
# 파일 상단에 추가
import streamlit.components.v1 as components

# Google Analytics 스크립트
components.html("""
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
""", height=0)
```

## 📞 지원

- **Streamlit 문서**: https://docs.streamlit.io
- **커뮤니티 포럼**: https://discuss.streamlit.io
- **GitHub Issues**: 저장소의 Issues 탭 활용

## ✅ 배포 완료 체크리스트

- [ ] GitHub 저장소 생성
- [ ] 로컬 코드 푸시 완료
- [ ] Streamlit Cloud 계정 생성
- [ ] 앱 배포 완료
- [ ] 공개 URL 접속 확인
- [ ] 모든 기능 테스트 (응력 계산, 그래프, PDF/Excel 다운로드)
- [ ] URL 공유

---

**축하합니다! 🎉** 이제 전 세계 누구나 접속할 수 있는 공개 웹 애플리케이션이 완성되었습니다!

배포 URL: `https://YOUR_APP_NAME.streamlit.app`
