# ⚡ 빠른 시작 가이드 - 5분 안에 배포하기

## 🎯 목표
이 애플리케이션을 **무료 공개 웹사이트**로 만들어 누구나 접속할 수 있게 합니다.

## 📝 따라하기

### 1️⃣ GitHub 저장소 생성 (1분)

1. 브라우저에서 https://github.com/new 접속
2. 다음과 같이 입력:
   - **Repository name**: `buckle-strength-analyzer`
   - **Public** 선택
   - ❌ 다른 체크박스는 모두 **해제**
3. **Create repository** 버튼 클릭

### 2️⃣ 코드를 GitHub에 업로드 (1분)

저장소 생성 후 나타나는 화면에서 **...or push an existing repository** 섹션의 명령어를 복사하거나, 아래 명령어를 실행:

**터미널/CMD에서 실행:**

```bash
cd c:\Users\kimsoobok\strength

# GitHub 저장소 연결 (YOUR_USERNAME을 본인 GitHub 아이디로 변경!)
git remote add origin https://github.com/YOUR_USERNAME/buckle-strength-analyzer.git

# 코드 업로드
git branch -M main
git push -u origin main
```

**⚠️ 중요**: `YOUR_USERNAME`을 본인의 GitHub 사용자명으로 변경하세요!

**예시:**
- GitHub 아이디가 `kimsoobok`이면:
  ```bash
  git remote add origin https://github.com/kimsoobok/buckle-strength-analyzer.git
  ```

### 3️⃣ Streamlit Cloud 배포 (3분)

1. https://streamlit.io/cloud 접속
2. **Sign in with GitHub** 클릭
3. GitHub 계정으로 로그인
4. **New app** 버튼 클릭
5. 다음과 같이 입력:
   - **Repository**: 방금 만든 `buckle-strength-analyzer` 선택
   - **Branch**: `main`
   - **Main file path**: `buckle_strength_analyzer.py`
6. **Deploy!** 버튼 클릭
7. 2-3분 대기 (자동 배포 중)

### 4️⃣ 완료! 🎉

배포가 완료되면 다음과 같은 URL이 생성됩니다:

```
https://YOUR_USERNAME-buckle-strength-analyzer-XXXXX.streamlit.app
```

이 URL을 누구에게나 공유할 수 있습니다!

---

## 🔄 코드 수정 후 업데이트하는 방법

코드를 수정한 후:

```bash
cd c:\Users\kimsoobok\strength

git add .
git commit -m "업데이트 설명"
git push
```

Streamlit Cloud가 자동으로 감지하여 사이트를 업데이트합니다!

---

## ❓ 문제 해결

### GitHub 푸시 시 인증 오류

GitHub에서 Personal Access Token이 필요합니다:

1. GitHub 로그인 → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. **Generate new token (classic)** 클릭
3. 이름 입력, `repo` 체크박스 선택
4. 토큰 생성 후 **복사** (다시 볼 수 없음!)
5. 다음 명령어 실행:

```bash
cd c:\Users\kimsoobok\strength
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/buckle-strength-analyzer.git
git push -u origin main
```

### Streamlit Cloud에 저장소가 안 보임

- Streamlit Cloud에서 **GitHub 권한 재설정** 필요
- https://streamlit.io/cloud → Settings → GitHub → Reconnect

---

## 📚 더 자세한 설명

[DEPLOYMENT.md](DEPLOYMENT.md) 파일을 참고하세요.

## ✅ 체크리스트

- [ ] GitHub 저장소 생성 완료
- [ ] 코드 푸시 완료 (`git push` 성공)
- [ ] Streamlit Cloud 배포 완료
- [ ] 공개 URL 접속 확인
- [ ] 응력 계산 테스트
- [ ] PDF/Excel 다운로드 테스트

---

**축하합니다!** 이제 전 세계 누구나 사용할 수 있는 공개 웹 도구가 완성되었습니다! 🚀
