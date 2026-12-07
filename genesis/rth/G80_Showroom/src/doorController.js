import * as THREE from 'three';
import { DOOR_CONFIG } from './config.js';

/**
 * Dual-mode Door Controller:
 *  1) Priority: GLB AnimationClip tracks (splits shared or per-door clips so every door works independently).
 *  2) Fallback: Direct Three.js hinge rotation on mapped Door_* nodes if no animation clips exist.
 */
export function createDoorController(vehicleAsset) {
  const { root, animations, partRegistry, isPlaceholder } = vehicleAsset;
  const mixer = new THREE.AnimationMixer(root);

  const states = { FL: false, FR: false, RL: false, RR: false };
  const progress = { FL: 0, FR: 0, RL: 0, RR: 0 }; // 0 = closed, 1 = open
  const doorHandles = {};

  function findClipForDoor(doorKey, objectName) {
    if (!animations || animations.length === 0) return null;

    const configuredNames = DOOR_CONFIG.clipNames[doorKey] || [];
    for (const cname of configuredNames) {
      const exact = animations.find((c) => c.name === cname);
      if (exact) return exact;
    }

    // Extract tracks targeting this specific door node from any GLB clip
    const matchingTracks = [];
    for (const clip of animations) {
      for (const track of clip.tracks) {
        const targetNode = track.name.split('.')[0];
        if (targetNode === objectName || targetNode === `Door_${doorKey}`) {
          matchingTracks.push(track.clone());
        }
      }
      if (matchingTracks.length > 0) {
        // Use first half if clip is symmetric closed->open->closed (e.g. 1..30..60)
        return new THREE.AnimationClip(`Door_${doorKey}_Clip`, -1, matchingTracks);
      }
    }
    return null;
  }

  for (const [doorKey, cfg] of Object.entries(DOOR_CONFIG.doors)) {
    const node = partRegistry[cfg.objectKey] || null;
    const clip = DOOR_CONFIG.preferAnimationClips && node ? findClipForDoor(doorKey, node.name) : null;

    if (clip) {
      const action = mixer.clipAction(clip);
      action.setLoop(THREE.LoopOnce, 1);
      action.clampWhenFinished = true;
      action.enabled = true;
      action.play();
      action.paused = true;

      // Detect if clip loops back to 0 at end (closed -> open -> closed) so peak open is half duration
      const maxTime = clip.duration > 0 ? clip.duration : DOOR_CONFIG.animationDurationSec;
      doorHandles[doorKey] = {
        mode: 'animation',
        node,
        action,
        openTime: maxTime,
      };
    } else if (node) {
      const axis = cfg.axis || 'y';
      doorHandles[doorKey] = {
        mode: isPlaceholder ? 'placeholder-pivot' : 'pivot-fallback',
        node,
        axis,
        baseAngle: node.rotation[axis],
        targetDelta: cfg.openDirection * THREE.MathUtils.degToRad(cfg.openAngleDeg),
      };
    } else {
      doorHandles[doorKey] = {
        mode: 'unavailable',
        node: null,
      };
    }
  }

  function setDoorOpen(doorKey, isOpen) {
    if (!(doorKey in states)) return false;
    states[doorKey] = Boolean(isOpen);
    return true;
  }

  function toggleDoor(doorKey) {
    if (!(doorKey in states)) return false;
    states[doorKey] = !states[doorKey];
    return states[doorKey];
  }

  function openAllDoors() {
    for (const k of Object.keys(states)) {
      states[k] = true;
    }
  }

  function closeAllDoors() {
    for (const k of Object.keys(states)) {
      states[k] = false;
    }
  }

  function getDoorStates() {
    return { ...states };
  }

  function getControlModeSummary() {
    const modes = new Set(Object.values(doorHandles).map((h) => h.mode));
    if (modes.has('animation')) return 'GLB AnimationClip';
    if (modes.has('pivot-fallback')) return 'Three.js Pivot Rotation';
    if (modes.has('placeholder-test') || modes.has('placeholder-pivot')) return '테스트 모델 피벗';
    return '연결 대기';
  }

  function update(deltaSec) {
    const step = deltaSec / Math.max(0.1, DOOR_CONFIG.animationDurationSec);

    for (const [doorKey, handle] of Object.entries(doorHandles)) {
      const target = states[doorKey] ? 1 : 0;
      const current = progress[doorKey];
      if (Math.abs(target - current) > 0.0005) {
        if (target > current) {
          progress[doorKey] = Math.min(1, current + step);
        } else {
          progress[doorKey] = Math.max(0, current - step);
        }
      } else {
        progress[doorKey] = target;
      }

      const p = progress[doorKey];
      // Smoothstep easing for natural door swing feel
      const eased = p * p * (3 - 2 * p);

      if (handle.mode === 'animation') {
        handle.action.time = eased * handle.openTime;
      } else if (handle.mode === 'pivot-fallback' || handle.mode === 'placeholder-pivot') {
        handle.node.rotation[handle.axis] = handle.baseAngle + eased * handle.targetDelta;
      }
    }

    mixer.update(0);
  }

  return {
    setDoorOpen,
    toggleDoor,
    openAllDoors,
    closeAllDoors,
    getDoorStates,
    getControlModeSummary,
    update,
  };
}
