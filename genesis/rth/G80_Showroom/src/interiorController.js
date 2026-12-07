import { CAMERA_PRESETS } from './config.js';

/**
 * Manage Interior camera presets, exterior return, and placeholder/missing-interior notices.
 */
export function createInteriorController(cameraController, vehicleAsset) {
  let inInteriorView = false;
  let activeSeatKey = null;

  const hasInteriorMeshes = Boolean(
    vehicleAsset.partRegistry.Interior ||
      vehicleAsset.partRegistry.Dashboard ||
      vehicleAsset.partRegistry.Seat_FL
  );

  function enterInteriorView(presetKey = 'interior') {
    const preset = CAMERA_PRESETS[presetKey];
    if (!preset || !preset.isInterior) return { ok: false };

    inInteriorView = true;
    activeSeatKey = presetKey;
    cameraController.transitionToPreset(presetKey, 0.9);

    let notice = null;
    if (vehicleAsset.isPlaceholder) {
      notice =
        '임시 테스트 모델 상태입니다. 실제 G80 실내 디자인은 최종 Blender GLB 모델 연결 후 표시됩니다.';
    } else if (!hasInteriorMeshes) {
      notice =
        '현재 GLB 모델에서 실내 오브젝트(Interior, Dashboard, Seat_*)를 찾지 못했습니다. config.js 매핑을 확인해 주세요.';
    }

    return {
      ok: true,
      presetKey,
      isPlaceholder: vehicleAsset.isPlaceholder,
      hasInteriorMeshes,
      notice,
    };
  }

  function exitToExterior() {
    inInteriorView = false;
    activeSeatKey = null;
    cameraController.transitionToPreset('front34', 0.85);
    return { ok: true };
  }

  return {
    enterInteriorView,
    exitToExterior,
    isInteriorActive: () => inInteriorView,
    getActiveSeatKey: () => activeSeatKey,
    hasInteriorMeshes: () => hasInteriorMeshes,
  };
}
