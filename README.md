# DiceRoll Discord Bot

접두사 없이 메시지 전체가 주사위 식이면 자동으로 굴리는 독립형 Discord 봇입니다.

## 지원 문법

- `d20` 또는 `1d20`
- `3d6`
- `2d10+5`, `4d8-2`
- `4d6kh3` : 높은 값 3개 유지
- `4d6kl2` : 낮은 값 2개 유지

주사위 개수는 최대 100개, 면 수는 2~1,000,000으로 제한합니다.
일반 문장 안에 포함된 주사위 표기는 실행하지 않습니다.

## Discord 개발자 포털 설정

1. https://discord.com/developers/applications 에서 New Application을 누릅니다.
2. Bot 메뉴에서 봇을 생성하고 토큰을 발급합니다.
3. Bot > Privileged Gateway Intents에서 **Message Content Intent**를 켭니다.
4. OAuth2 > URL Generator에서 `bot`을 선택하고 `Send Messages`, `Embed Links`, `Read Message History` 권한을 체크해 서버에 초대합니다.

## 로컬 실행

Python 3.10 이상을 권장합니다.

```bash
pip install -r requirements.txt
```

환경 변수 `DISCORD_TOKEN`에 봇 토큰을 설정한 뒤 실행합니다.

```bash
python bot.py
```

## Render 배포

1. 이 폴더를 새 GitHub 저장소에 올립니다.
2. Render에서 New > Blueprint를 선택해 저장소를 연결합니다.
3. `DISCORD_TOKEN` 환경 변수에 봇 토큰을 입력합니다.
4. 배포가 완료되면 Worker가 계속 실행됩니다.

토큰은 코드나 GitHub 저장소에 올리지 말고 Render 환경 변수에만 저장하세요.
