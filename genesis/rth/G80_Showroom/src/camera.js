import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CAMERA_PRESETS } from './config.js';

/**
 * Manage PerspectiveCamera, OrbitControls (mouse, wheel, touch), and smooth preset transitions.
 */
export function createCameraController(renderer, container) {
  const width = container.clientWidth || window.innerWidth;
  const height = container.clientHeight || window.innerHeight;

  const initial = CAMERA_PRESETS.front34;
  const camera = new THREE.PerspectiveCamera(initial.fov, width / height, 0.08, 120);
  camera.position.set(...initial.position);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(...initial.target);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.enablePan = false;
  controls.rotateSpeed = 0.72;
  controls.zoomSpeed = 0.9;
  controls.touches = {
    ONE: THREE.TOUCH.ROTATE,
    TWO: THREE.TOUCH.DOLLY_PAN,
  };
  applyControlLimits(false);
  controls.update();

  let activeTransition = null;
  let currentPresetKey = 'front34';

  function applyControlLimits(isInterior) {
    if (isInterior) {
      controls.minDistance = 0.15;
      controls.maxDistance = 2.4;
      controls.minPolarAngle = 0.2;
      controls.maxPolarAngle = Math.PI * 0.85;
    } else {
      controls.minDistance = 2.6;
      controls.maxDistance = 14.0;
      controls.minPolarAngle = 0.12;
      controls.maxPolarAngle = Math.PI * 0.485;
    }
  }

  // Cancel preset tween immediately if user grabs camera manually
  controls.addEventListener('start', () => {
    activeTransition = null;
  });

  function transitionToPreset(presetKey, durationSec = 0.85) {
    const preset = CAMERA_PRESETS[presetKey];
    if (!preset) return false;

    currentPresetKey = presetKey;
    applyControlLimits(Boolean(preset.isInterior));

    activeTransition = {
      elapsed: 0,
      duration: Math.max(0.05, durationSec),
      startPos: camera.position.clone(),
      endPos: new THREE.Vector3(...preset.position),
      startTarget: controls.target.clone(),
      endTarget: new THREE.Vector3(...preset.target),
      startFov: camera.fov,
      endFov: preset.fov,
    };
    return true;
  }

  function resetCamera() {
    return transitionToPreset('front34', 0.85);
  }

  function resize(w, h) {
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function update(deltaSec) {
    if (activeTransition) {
      activeTransition.elapsed += deltaSec;
      const rawT = Math.min(1, activeTransition.elapsed / activeTransition.duration);
      // Cubic ease-in-out
      const t = rawT < 0.5 ? 4 * rawT * rawT * rawT : 1 - Math.pow(-2 * rawT + 2, 3) / 2;

      camera.position.lerpVectors(activeTransition.startPos, activeTransition.endPos, t);
      controls.target.lerpVectors(activeTransition.startTarget, activeTransition.endTarget, t);
      camera.fov = THREE.MathUtils.lerp(activeTransition.startFov, activeTransition.endFov, t);
      camera.updateProjectionMatrix();

      if (rawT >= 1) {
        activeTransition = null;
      }
    }
    controls.update();
  }

  return {
    camera,
    controls,
    transitionToPreset,
    resetCamera,
    resize,
    update,
    getCurrentPresetKey: () => currentPresetKey,
  };
}
