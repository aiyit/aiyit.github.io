import * as THREE from 'three';
import { createShowroomScene } from './scene.js';
import { createCameraController } from './camera.js';
import { loadVehicleAsset } from './vehicle.js';
import { createDoorController } from './doorController.js';
import { createInteriorController } from './interiorController.js';
import { createShowroomUI } from './ui.js';

async function initShowroom() {
  const viewportEl = document.getElementById('viewport-container');
  const loadingOverlay = document.getElementById('loading-overlay');

  const { scene, renderer } = createShowroomScene(viewportEl);
  const cameraController = createCameraController(renderer, viewportEl);

  const vehicleAsset = await loadVehicleAsset(scene);
  const doorController = createDoorController(vehicleAsset);
  const interiorController = createInteriorController(cameraController, vehicleAsset);

  createShowroomUI({
    vehicleAsset,
    cameraController,
    doorController,
    interiorController,
  });

  if (loadingOverlay) {
    loadingOverlay.classList.add('is-hidden');
    setTimeout(() => {
      loadingOverlay.hidden = true;
    }, 350);
  }

  function handleResize() {
    const w = viewportEl.clientWidth || window.innerWidth;
    const h = viewportEl.clientHeight || window.innerHeight;
    renderer.setSize(w, h);
    cameraController.resize(w, h);
  }
  window.addEventListener('resize', handleResize);

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const delta = Math.min(clock.getDelta(), 0.05);
    doorController.update(delta);
    cameraController.update(delta);
    renderer.render(scene, cameraController.camera);
  }
  animate();
}

initShowroom().catch((err) => {
  console.error('[Genesis G80 Showroom] Initialization failed:', err);
  const overlay = document.getElementById('loading-overlay');
  if (overlay) {
    overlay.innerHTML =
      '<div class="loading-box"><p class="loading-title">3D 뷰어 초기화 오류</p><p class="loading-sub">콘솔 로그를 확인해 주세요.</p></div>';
  }
});
