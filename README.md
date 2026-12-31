# solitaire
Android Solitaire card game

![screen_shot](https://github.com/chobocho/solitaire2/blob/master/doc/screen_shot.jpg)

## 빌드

```bash
./build-android.sh             # 디버그 APK
./build-android.sh --release   # 스토어용 AAB (서명 전. 버전 코드가 1 오름)
./build-android.sh --all       # 둘 다        (Windows: build-android.bat)
```

결과물은 `output/`에 모입니다. Node.js, JDK 17~21, 안드로이드 SDK(platform 37.1, build-tools 37.0.0)가 필요합니다.
릴리스 빌드가 성공하면 바뀐 `src/solitaire/app/versioninfo.properties`를 커밋합니다.

게임은 [solitaire_web](https://github.com/chobocho/solitaire_web)의 배포본입니다. 새로 넣으려면 다음을 돌리고, 바뀐 `assets/index.html`을 커밋합니다.

```bash
src/solitaire/sync_html.sh <solitaire_web 저장소>
```
