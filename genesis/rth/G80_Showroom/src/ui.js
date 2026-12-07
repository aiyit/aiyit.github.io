import { CAMERA_PRESETS, DOOR_CONFIG, MODEL_CONFIG, VEHICLE_INFO } from './config.js';

/**
 * Wire up all UI interactions: camera views, doors, interior switcher, fullscreen, mobile sheet, and notices.
 */
export function createShowroomUI({
  vehicleAsset,
  cameraController,
  doorController,
  interiorController,
}) {
  const brandEl = document.getElementById('brand-name');
  const modelEl = document.getElementById('model-name');
  const specEl = document.getElementById('vehicle-spec-line');
  const modelBadgeEl = document.getElementById('model-status-badge');
  const placeholderBannerEl = document.getElementById('placeholder-banner');
  const interiorNoticeEl = document.getElementById('interior-notice');
  const interiorNoticeTextEl = document.getElementById('interior-notice-text');

  const controlPanelEl = document.getElementById('control-panel');
  const panelToggleBtn = document.getElementById('btn-toggle-panel');
  const fullscreenBtn = document.getElementById('btn-fullscreen');
  const inspectorModalEl = document.getElementById('mapping-modal');
  const btnOpenMapping = document.getElementById('btn-open-mapping');
  const btnCloseMapping = document.getElementById('btn-close-mapping');
  const mappingTableBody = document.getElementById('mapping-table-body');
  const doorModeEl = document.getElementById('door-control-mode');

  if (brandEl) brandEl.textContent = VEHICLE_INFO.brand.toUpperCase();
  if (modelEl) modelEl.textContent = VEHICLE_INFO.model;
  if (specEl) {
    specEl.textContent = `${VEHICLE_INFO.trim} · ${VEHICLE_INFO.dimensionsText} · 휠베이스 ${VEHICLE_INFO.wheelbaseText}`;
  }

  // Model Load Status & Placeholder Banner
  if (vehicleAsset.isPlaceholder) {
    if (modelBadgeEl) {
      modelBadgeEl.textContent = 'TEST PLACEHOLDER';
      modelBadgeEl.classList.add('is-placeholder');
    }
    if (placeholderBannerEl) {
      placeholderBannerEl.hidden = false;
    }
  } else {
    if (modelBadgeEl) {
      modelBadgeEl.textContent = 'GLB CONNECTED';
      modelBadgeEl.classList.add('is-connected');
    }
    if (placeholderBannerEl) {
      placeholderBannerEl.hidden = true;
    }
  }

  if (doorModeEl) {
    doorModeEl.textContent = doorController.getControlModeSummary();
  }

  // Populate Object Mapping Status Inspector
  if (mappingTableBody) {
    const rows = Object.keys(MODEL_CONFIG.objectMapping).map((key) => {
      const foundObj = vehicleAsset.partRegistry[key];
      const statusClass = foundObj ? 'status-found' : 'status-missing';
      const statusText = foundObj ? `연결됨 (${foundObj.name})` : '미검출';
      return `<tr>
        <td><code>${key}</code></td>
        <td><span class="map-status ${statusClass}">${statusText}</span></td>
      </tr>`;
    });
    mappingTableBody.innerHTML = rows.join('');
  }

  function showInteriorNotice(text) {
    if (!interiorNoticeEl || !interiorNoticeTextEl) return;
    if (!text) {
      interiorNoticeEl.hidden = true;
      return;
    }
    interiorNoticeTextEl.textContent = text;
    interiorNoticeEl.hidden = false;
  }

  // Camera Dock Buttons
  const camButtons = document.querySelectorAll('[data-camera-preset]');
  function updateActiveCameraButtons(activeKey) {
    camButtons.forEach((btn) => {
      btn.classList.toggle('is-active', btn.dataset.cameraPreset === activeKey);
    });
  }

  camButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.cameraPreset;
      const preset = CAMERA_PRESETS[key];
      if (!preset) return;

      if (preset.isInterior) {
        const res = interiorController.enterInteriorView(key);
        showInteriorNotice(res.notice);
      } else {
        interiorController.exitToExterior();
        cameraController.transitionToPreset(key, 0.85);
        showInteriorNotice(null);
      }
      updateActiveCameraButtons(key);
    });
  });

  const resetCamBtn = document.getElementById('btn-camera-reset');
  if (resetCamBtn) {
    resetCamBtn.addEventListener('click', () => {
      interiorController.exitToExterior();
      cameraController.resetCamera();
      showInteriorNotice(null);
      updateActiveCameraButtons('front34');
    });
  }

  // Interior Controls
  const interiorButtons = document.querySelectorAll('[data-interior-preset]');
  const exitInteriorBtn = document.getElementById('btn-exit-interior');

  function updateInteriorButtons(activeKey) {
    interiorButtons.forEach((btn) => {
      btn.classList.toggle('is-active', btn.dataset.interiorPreset === activeKey);
    });
    if (exitInteriorBtn) {
      exitInteriorBtn.classList.toggle('is-active', activeKey === null);
    }
  }

  interiorButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.interiorPreset;
      const res = interiorController.enterInteriorView(key);
      showInteriorNotice(res.notice);
      updateInteriorButtons(key);
      updateActiveCameraButtons(key);
    });
  });

  if (exitInteriorBtn) {
    exitInteriorBtn.addEventListener('click', () => {
      interiorController.exitToExterior();
      showInteriorNotice(null);
      updateInteriorButtons(null);
      updateActiveCameraButtons('front34');
    });
  }

  // Door Controls
  const doorButtons = document.querySelectorAll('[data-door-key]');
  function refreshDoorButtons() {
    const states = doorController.getDoorStates();
    doorButtons.forEach((btn) => {
      const key = btn.dataset.doorKey;
      const isOpen = Boolean(states[key]);
      btn.classList.toggle('is-open', isOpen);
      const stateTag = btn.querySelector('.door-btn-state');
      if (stateTag) {
        stateTag.textContent = isOpen ? '열림' : '닫힘';
      }
      btn.setAttribute('aria-pressed', String(isOpen));
    });
  }

  doorButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.doorKey;
      if (!(key in DOOR_CONFIG.doors)) return;
      doorController.toggleDoor(key);
      refreshDoorButtons();
    });
  });

  const openAllBtn = document.getElementById('btn-doors-open-all');
  const closeAllBtn = document.getElementById('btn-doors-close-all');
  if (openAllBtn) {
    openAllBtn.addEventListener('click', () => {
      doorController.openAllDoors();
      refreshDoorButtons();
    });
  }
  if (closeAllBtn) {
    closeAllBtn.addEventListener('click', () => {
      doorController.closeAllDoors();
      refreshDoorButtons();
    });
  }

  // Fullscreen Toggle
  if (fullscreenBtn) {
    fullscreenBtn.addEventListener('click', async () => {
      try {
        if (!document.fullscreenElement) {
          await document.documentElement.requestFullscreen();
        } else {
          await document.exitFullscreen();
        }
      } catch (err) {
        console.warn('Fullscreen request unavailable:', err);
      }
    });

    document.addEventListener('fullscreenchange', () => {
      const isFs = Boolean(document.fullscreenElement);
      fullscreenBtn.textContent = isFs ? '전체 화면 종료' : '전체 화면';
      fullscreenBtn.classList.toggle('is-active', isFs);
    });
  }

  // Mobile / Collapsible Control Panel Toggle
  if (panelToggleBtn && controlPanelEl) {
    panelToggleBtn.addEventListener('click', () => {
      const collapsed = controlPanelEl.classList.toggle('is-collapsed');
      panelToggleBtn.textContent = collapsed ? '조작 패널 열기' : '패널 닫기';
    });
  }

  // Object Mapping Modal
  if (btnOpenMapping && inspectorModalEl) {
    btnOpenMapping.addEventListener('click', () => {
      inspectorModalEl.hidden = false;
    });
  }
  if (btnCloseMapping && inspectorModalEl) {
    btnCloseMapping.addEventListener('click', () => {
      inspectorModalEl.hidden = true;
    });
  }
  if (inspectorModalEl) {
    inspectorModalEl.addEventListener('click', (e) => {
      if (e.target === inspectorModalEl) {
        inspectorModalEl.hidden = true;
      }
    });
  }

  refreshDoorButtons();
  updateActiveCameraButtons('front34');
  updateInteriorButtons(null);
}
