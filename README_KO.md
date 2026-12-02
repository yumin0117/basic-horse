# 기본 말 — Basic Horse

불꽃·갑옷·체인을 제거한 기본 말입니다. React 360도 뷰어, GLB 모델, Blender 원본을 제공합니다.

## 실행

Node.js 22.12 이상 설치 후 프로젝트 폴더에서:

```sh
npm install
npm run dev
```

표시된 주소로 접속합니다. 배포용 빌드: `npm run build`. 빌드 확인: `npm run preview`.
pnpm 11은 `pnpm install --frozen-lockfile` 후 `pnpm dev`로 실행합니다.
Windows 실행 파일은 의존성을 설치한 뒤 사용하세요.

## 모델 재사용

- `public/assets/horse.glb`: 말·눈·갈기·꼬리와 반복 질주 애니메이션. 외부 이미지나 캐시가 필요 없습니다.
- `Basic_Horse.blend`: 편집 가능한 Blender 원본. Space로 재생, 마우스 가운데 버튼으로 회전합니다.
- `assets/Horse.glb`: 재생성용 수정 전 원본.

뼈대 리깅 대신 **24개의 모프(Shape Key) 포즈**를 사용합니다. 뼈대 애니메이션 리타기팅은 포함되지 않습니다. 제자리에서 달리므로 이동은 상위 오브젝트에 적용하세요. GLB는 +Z, Blender는 -Y 방향을 보고 높이는 약 2.7m입니다. GLB에는 바닥·조명·카메라가 없습니다.

GLB 동작은 30fps에서 0.8초이며 웹에서는 0.8/0.48배로 재생합니다. Blender는 50fps로 0.48초마다 반복합니다. 프레임 1과 25는 같은 포즈입니다.

갈기와 꼬리는 개별 털 가닥 대신 굵고 겹쳐진 입체 덩어리로 표현하며 질주 동작에 맞춰 움직입니다.

## 조작

왼쪽 드래그: 360도 회전 / 오른쪽 드래그: 이동 / 휠: 확대·축소
Space: 재생·정지 / R: 시점 초기화
화면에서 재생 속도, 자동 회전, 측면·정면·후면을 선택할 수 있습니다.

## Blender 재생성

Blender 5.3에서 확인했습니다. Blender에 포함된 Python만 사용합니다.

```sh
blender --background --factory-startup --python-exit-code 1 --python blender/build_scene.py
```

미리보기 렌더는 뒤에 `-- --render-preview`를 붙이세요.
이 명령은 `Basic_Horse.blend`와 GLB를 덮어씁니다. 수동 편집본은 먼저 다른 이름으로 저장하세요. 웹 빌드 갱신: `npm run build`.

## 재사용 조건

Apache-2.0으로 공유합니다. 원본 말과 질주 동작: Mirada / ROME (3 Dreams of Black).
재배포 시 LICENSE, NOTICE 및 해당 출처 고지를 유지하세요. 라이브러리는 각각의 라이선스를 따릅니다. 상세 출처와 수정 내역: CREDITS.md.
