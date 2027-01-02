# 솔리테어 (Solitaire)

안드로이드용 클론다이크 솔리테어 카드 게임입니다. 게임은 웹([solitaire_web](https://github.com/chobocho/solitaire_web))으로 만들고, 이 저장소의 앱이 그것을 WebView로 보여 줍니다. 게임 파일이 앱 안에 들어 있어 인터넷 없이 할 수 있습니다.

| 시작 로고 | 시작 화면 | 새 판 | 게임 중 |
|:---:|:---:|:---:|:---:|
| <img src="doc/splash.jpg" width="200" alt="왕관과 카드가 그려진 시작 로고"> | <img src="doc/title.jpg" width="200" alt="이어하기, 난이도, 새 게임 단추가 있는 시작 화면"> | <img src="doc/deal.jpg" width="200" alt="카드를 막 나누어 놓은 새 판"> | <img src="doc/play.jpg" width="200" alt="큰 숫자 카드로 게임하는 화면"> |

| 그림 카드와 파란 펠트 | 화면 꾸미기 | 도움말 |
|:---:|:---:|:---:|
| <img src="doc/blue.jpg" width="200" alt="파란 배경에 그림 카드를 쓴 화면"> | <img src="doc/decorate.jpg" width="200" alt="카드 앞면, 뒷면, 배경을 고르는 화면"> | <img src="doc/help.jpg" width="200" alt="도움말 차례 아홉 가지"> |

Galaxy S25에서 찍은 화면입니다(웹 게임 2.6.1).

## 게임

- **난이도**: 하, 중, 상은 풀 수 있는 판만 나옵니다. 랜덤은 풀 수 없는 판이 나올 수도 있습니다.
- **카드 더미**: 한 장씩이나 세 장씩 뒤집고(설정에서 고름), 몇 번이든 다시 넘길 수 있습니다.
- **통계**: 난이도마다 둔 판, 승률, 최고 기록과 연승을 봅니다. 한 장 뽑기와 세 장 뽑기를 따로 셉니다.
- **옮기기**: 끌어서 놓습니다. 두 번 누르면 오른쪽 위 칸으로 올라갑니다.
- **단추**: 새 게임, 다시 하기(같은 배열로 처음부터), 되돌리기(처음까지), 자동완성, 일시정지
- **저절로 일시정지**: 다른 앱으로 가거나 화면을 끄면 멈추고, 돌아와서 "계속하기"를 누르면 이어집니다.
- **저장**: 한 수마다 기기에 저장하고, 다음에 켜면 이어서 할 수 있습니다.
- **꾸미기**: 카드 앞면 3가지, 뒷면 6가지, 배경 2가지
- **설정**: 효과음, 음악, 진동, 이펙트, 시작 로고를 각각 켜고 끕니다.
- **뒤로 가기**: 열린 창을 닫고, 없으면 종료할지 묻습니다. 묻는 중에 한 번 더 누르면 종료합니다.

키보드로도 할 수 있습니다. 글쇠는 게임 안의 도움말에 있습니다.

## 빌드

필요한 것:

- Node.js
- JDK 17~21
- 안드로이드 SDK (platform 37.1, build-tools 37.0.0)

```bash
./build-android.sh             # 디버그 APK
./build-android.sh --release   # 스토어용 AAB (서명 전. 버전 코드가 1 오름)
./build-android.sh --all       # 둘 다
```

Windows에서는 `build-android.bat`을 같은 옵션으로 씁니다. AAB를 만들 때 안드로이드 린트를 건너뛰려면 `--no-lint`를 붙입니다.

결과물은 `output/`에 모입니다. 앱은 Android 8.0(API 26) 이상에서 돌아갑니다.

### 버전

버전은 `src/solitaire/app/build.gradle`이 매깁니다. 릴리스 빌드가 성공하면 `src/solitaire/app/versioninfo.properties`가 바뀌므로 커밋합니다.

버전 이름 `0.1216.GA1.25`는 이렇게 읽습니다.

| 부분 | 뜻 |
|---|---|
| `0.1216` | 고정된 머리 번호 |
| `G` | 연도 (A=2021, G=2027) |
| `A` | 월 (A=1월, L=12월) |
| `1` | 이번 달 릴리스 횟수 |
| `25` | 빌드 횟수 |

## 웹 게임 새로 넣기

solitaire_web 저장소를 받아 둔 다음 아래를 돌리고, 바뀐 `src/solitaire/app/src/main/assets/index.html`을 커밋합니다. 자리를 적지 않으면 이 저장소와 나란히 있는 `solitaire_web`을 씁니다.

```bash
src/solitaire/sync_html.sh <solitaire_web 저장소>
```

## 아이콘과 스토어 이미지

둘 다 Python과 Pillow가 필요하고, solitaire_web의 원화를 씁니다.

```bash
python src/solitaire/tools/gen-icon.py <solitaire_web 저장소>   # 앱 아이콘
python store/make_store.py <solitaire_web 저장소>               # Play 스토어 등록 이미지
```

`make_store.py`는 `store/raw/`의 캡처로 스크린샷을 만듭니다. Windows의 Noto Sans KR 글꼴(`C:/Windows/Fonts/NotoSansKR-VF.ttf`)도 있어야 합니다.

## 폴더

| 자리 | 내용 |
|---|---|
| `src/solitaire/` | 안드로이드 프로젝트 |
| `src/solitaire/app/src/main/assets/index.html` | 앱에 든 웹 게임 |
| `store/` | Play 스토어 등록 이미지와 원본 캡처, 개인정보처리방침의 원본 |
| `doc/` | README의 스크린샷 |

## 라이선스

[MIT 라이선스](LICENSE)입니다. 게임에 든 Noto Sans KR 글꼴은 SIL Open Font License 1.1을 따릅니다.
