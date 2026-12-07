# Genesis G80 2026 Interactive 3D Web Showroom

Genesis G80 2026 기본형 3D 웹 쇼룸 프로젝트입니다.  
최종 Blender GLB 모델이 도착하기 전에도 전체 쇼룸 UI, 카메라 프리셋, 도어/실내 컨트롤러가 독립적으로 동작하며, 추후 `public/models/G80_2026.glb` 파일만 추가하면 즉시 실제 G80 모델로 전환되도록 설계되어 있습니다.

---

## 1. 프로젝트 구조

```text
G80_Showroom/
├── index.html
├── package.json
├── README.md
├── public/
│   ├── models/
│   │   └── G80_2026.glb          # 추후 최종 Blender 모델(.glb) 배치 경로
│   └── textures/
├── src/
│   ├── config.js                 # 모델 경로, 오브젝트 이름 매핑, 도어/카메라 설정
│   ├── main.js                   # 앱 진입점 및 렌더 루프
│   ├── scene.js                  # Three.js 렌더러, 조명, 스튜디오 환경, 쇼룸 바닥
│   ├── camera.js                 # OrbitControls(마우스/휠/터치) 및 시점 전환
│   ├── vehicle.js                # GLTFLoader + 임시 테스트 모델 폴백
│   ├── doorController.js         # AnimationClip 우선 + Pivot 직접 회전 폴백
│   ├── interiorController.js     # 실내 보기 전환 및 임시 모델 안내 처리
│   └── ui.js                     # 쇼룸 UI 이벤트 바인딩
└── styles/
    └── style.css                 # 다크 럭셔리 쇼룸 반응형 스타일
```

---

## 2. 실행 방법

```bash
cd G80_Showroom
npm install
npm run dev
```

브라우저에서 출력된 로컬 주소(기본 `http://localhost:5173`)로 접속합니다.  
프로덕션 빌드 확인:

```bash
npm run build
npm run preview
```

---

## 3. 추후 Claude 최종 Blender GLB 모델 연결 방법

1. Blender에서 완성된 Genesis G80 모델을 **glTF Binary (`.glb`)** 형식으로 내보냅니다.
2. 파일을 아래 위치에 저장합니다.
   ```text
   G80_Showroom/public/models/G80_2026.glb
   ```
3. 브라우저를 새로고침하면 임시 테스트 모델 배너가 사라지고 실제 `G80_2026.glb`가 자동 로드됩니다.
4. 만약 실제 GLB 내부 오브젝트 이름, 축 방향, 도어 회전 방향이 다르다면 **`src/config.js`만 수정**합니다.
   - `MODEL_CONFIG.objectMapping`: `Body`, `Hood`, `Trunk`, `Door_FL/FR/RL/RR`, `Wheel_FL/FR/RL/RR`, `Interior`, `Dashboard`, `Steering_Wheel`, `Seat_FL/FR/RL/RR` 매핑 별칭 추가
   - `MODEL_CONFIG.modelRotationDeg`: 정면 방향이 `+X`가 아닌 경우 회전 보정
   - `DOOR_CONFIG`: GLB에 도어 애니메이션 클립이 있으면 우선 재생하며, 애니메이션이 없을 경우 피벗 회전 축/각도/방향 조정

---

## 4. 지원 기능

- **카메라 제어**: 마우스 드래그 회전, 휠 줌, 터치스크린 회전·핀치 줌, 7개 기본/실내 시점 전환 및 초기화
- **도어 제어**: 운전석 앞문(`Door_FL`), 조수석 앞문(`Door_FR`), 좌측 뒷문(`Door_RL`), 우측 뒷문(`Door_RR`) 개별 및 전체 열기/닫기
- **실내 보기**: 실내 전체, 운전석, 조수석, 뒷좌석 카메라 전환 및 외부 보기 복귀 (임시 모델 상태에서는 안내 메시지 표시)
- **모델 연결 상태 모달**: 상단 `모델 연결 정보` 버튼으로 예상 오브젝트 18종의 연결/미검출 상태를 즉시 확인 가능
