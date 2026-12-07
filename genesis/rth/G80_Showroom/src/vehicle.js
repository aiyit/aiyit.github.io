import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MODEL_CONFIG } from './config.js';

/**
 * Resolve expected object names (with aliases) inside a loaded or placeholder vehicle root.
 */
export function buildPartRegistry(root) {
  const byName = new Map();
  root.traverse((obj) => {
    if (obj.name) {
      byName.set(obj.name, obj);
    }
  });

  const registry = {};
  const missingParts = [];

  for (const [canonicalKey, aliases] of Object.entries(MODEL_CONFIG.objectMapping)) {
    let found = null;
    for (const candidate of aliases) {
      if (byName.has(candidate)) {
        found = byName.get(candidate);
        break;
      }
    }
    if (found) {
      registry[canonicalKey] = found;
    } else {
      missingParts.push(canonicalKey);
    }
  }

  return { registry, missingParts, totalMeshCount: byName.size };
}

/**
 * Create a clearly marked TEMPORARY TEST PLACEHOLDER vehicle when G80_2026.glb is not yet present.
 * Uses Three.js coordinates (+X Front, +Y Up, -Z Left) matching glTF export of Blender (+X/+Y/+Z).
 */
function createTemporaryTestVehicle() {
  const root = new THREE.Group();
  root.name = 'G80_Test_Placeholder_Root';

  const bodyMat = new THREE.MeshStandardMaterial({
    color: 0x3b4452,
    roughness: 0.34,
    metalness: 0.58,
  });
  const accentMat = new THREE.MeshStandardMaterial({
    color: 0xc2cbd6,
    roughness: 0.2,
    metalness: 0.9,
  });
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0x6f879e,
    roughness: 0.08,
    metalness: 0.0,
    transparent: true,
    opacity: 0.38,
  });
  const tireMat = new THREE.MeshStandardMaterial({
    color: 0x15171c,
    roughness: 0.85,
  });
  const rimMat = new THREE.MeshStandardMaterial({
    color: 0xd0d6de,
    roughness: 0.22,
    metalness: 0.92,
  });
  const cabinMat = new THREE.MeshStandardMaterial({
    color: 0x20242c,
    roughness: 0.8,
  });
  const seatMat = new THREE.MeshStandardMaterial({
    color: 0x5c4335,
    roughness: 0.72,
  });

  const addBox = (name, size, pos, mat, parent = root) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), mat);
    mesh.name = name;
    mesh.position.set(...pos);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
    return mesh;
  };

  // Main Body Silhouette (~5.005m x 1.465m x 1.925m) — Test Blockout
  const bodyGroup = new THREE.Group();
  bodyGroup.name = 'Body';
  root.add(bodyGroup);

  // Lower chassis sill/floor + front/rear overhangs
  addBox('Body_Chassis_Floor', [4.98, 0.16, 1.72], [0.0, 0.22, 0.0], cabinMat, bodyGroup);
  addBox('Body_Front_Clip', [1.46, 0.62, 1.88], [1.77, 0.55, 0.0], bodyMat, bodyGroup);
  addBox('Body_Rear_Clip', [1.48, 0.70, 1.88], [-1.76, 0.59, 0.0], bodyMat, bodyGroup);
  addBox('Body_Roof_Panel', [1.45, 0.08, 1.42], [-0.15, 1.42, 0.0], bodyMat, bodyGroup);
  addBox('Body_B_Pillar_L', [0.09, 0.50, 0.06], [-0.12, 1.17, -0.80], bodyMat, bodyGroup);
  addBox('Body_B_Pillar_R', [0.09, 0.50, 0.06], [-0.12, 1.17, 0.80], bodyMat, bodyGroup);
  addBox('Hood', [1.38, 0.07, 1.66], [1.72, 0.87, 0.0], bodyMat, root);
  addBox('Trunk', [0.76, 0.08, 1.66], [-2.10, 0.95, 0.0], bodyMat, root);

  // Test grille & twin lamp strips
  addBox('Test_Grille', [0.06, 0.36, 0.78], [2.49, 0.50, 0.0], accentMat, bodyGroup);
  addBox('Test_Lamp_L', [0.06, 0.08, 0.36], [2.49, 0.66, -0.68], accentMat, bodyGroup);
  addBox('Test_Lamp_R', [0.06, 0.08, 0.36], [2.49, 0.66, 0.68], accentMat, bodyGroup);
  addBox('Test_Windshield', [0.68, 0.04, 1.38], [0.80, 1.17, 0.0], glassMat, bodyGroup);
  // Tilt windshield visually
  const ws = bodyGroup.getObjectByName('Test_Windshield');
  if (ws) ws.rotation.z = -0.68;

  // 4 Wheels (245/50R18 test proportions: radius 0.351m, width 0.245m)
  const wheelCoords = [
    ['Wheel_FL', 1.505, 0.351, -0.815],
    ['Wheel_FR', 1.505, 0.351, 0.815],
    ['Wheel_RL', -1.505, 0.351, -0.8185],
    ['Wheel_RR', -1.505, 0.351, 0.8185],
  ];
  for (const [wName, wx, wy, wz] of wheelCoords) {
    const wGroup = new THREE.Group();
    wGroup.name = wName;
    wGroup.position.set(wx, wy, wz);
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(0.351, 0.351, 0.245, 36), tireMat);
    tire.rotation.x = Math.PI / 2;
    tire.castShadow = true;
    wGroup.add(tire);
    const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.2286, 0.2286, 0.252, 24), rimMat);
    rim.rotation.x = Math.PI / 2;
    wGroup.add(rim);
    root.add(wGroup);
  }

  // 4 Articulated Test Doors with Hinge Pivots at Front Outer Corners
  const doorSpecs = [
    { name: 'Door_FL', xFront: 0.94, len: 1.02, z: -0.94, sideSign: -1 },
    { name: 'Door_FR', xFront: 0.94, len: 1.02, z: 0.94, sideSign: 1 },
    { name: 'Door_RL', xFront: -0.17, len: 0.82, z: -0.94, sideSign: -1 },
    { name: 'Door_RR', xFront: -0.17, len: 0.82, z: 0.94, sideSign: 1 },
  ];
  for (const d of doorSpecs) {
    const doorPivot = new THREE.Group();
    doorPivot.name = d.name;
    doorPivot.position.set(d.xFront, 0.60, d.z);
    root.add(doorPivot);

    const zCenterLocal = -d.sideSign * 0.035;
    addBox(`${d.name}_Panel`, [d.len, 0.62, 0.07], [-d.len * 0.5, 0.0, zCenterLocal], bodyMat, doorPivot);
    addBox(`${d.name}_Glass`, [d.len - 0.14, 0.42, 0.02], [-d.len * 0.5, 0.52, -d.sideSign * 0.11], glassMat, doorPivot);
    addBox(`${d.name}_Handle`, [0.18, 0.03, 0.03], [-d.len + 0.16, 0.22, d.sideSign * 0.02], accentMat, doorPivot);
  }

  // Minimal Placeholder Interior Objects (so camera presets & registry can be tested)
  const interiorGroup = new THREE.Group();
  interiorGroup.name = 'Interior';
  root.add(interiorGroup);

  addBox('Dashboard', [0.42, 0.30, 1.44], [0.72, 0.78, 0.0], cabinMat, interiorGroup);
  const swGroup = new THREE.Group();
  swGroup.name = 'Steering_Wheel';
  swGroup.position.set(0.45, 0.84, -0.36);
  const swRing = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.018, 10, 24), cabinMat);
  swRing.rotation.y = Math.PI / 2;
  swRing.rotation.x = 0.35;
  swGroup.add(swRing);
  interiorGroup.add(swGroup);

  addBox('Seat_FL', [0.52, 0.78, 0.46], [-0.05, 0.64, -0.36], seatMat, interiorGroup);
  addBox('Seat_FR', [0.52, 0.78, 0.46], [-0.05, 0.64, 0.36], seatMat, interiorGroup);
  addBox('Seat_RL', [0.50, 0.74, 0.52], [-0.74, 0.62, -0.36], seatMat, interiorGroup);
  addBox('Seat_RR', [0.50, 0.74, 0.52], [-0.74, 0.62, 0.36], seatMat, interiorGroup);

  return root;
}

/**
 * Load public/models/G80_2026.glb if present; otherwise gracefully load Temporary Test Placeholder.
 */
export async function loadVehicleAsset(scene) {
  const loader = new GLTFLoader();

  for (const url of MODEL_CONFIG.urlCandidates) {
    try {
      // Probe file existence and avoid SPA HTML fallback
      const headResp = await fetch(url, { method: 'GET' });
      if (!headResp.ok) continue;
      const contentType = headResp.headers.get('content-type') || '';
      if (contentType.includes('text/html')) continue;

      const buffer = await headResp.arrayBuffer();
      const gltf = await new Promise((resolve, reject) => {
        loader.parse(buffer, '', resolve, reject);
      });

      const root = gltf.scene;
      root.name = 'G80_2026_GLB_Root';

      const [rx, ry, rz] = MODEL_CONFIG.modelRotationDeg.map((d) => THREE.MathUtils.degToRad(d));
      root.rotation.set(rx, ry, rz);
      root.updateMatrixWorld(true);

      if (MODEL_CONFIG.autoScaleToLengthMeters) {
        const box = new THREE.Box3().setFromObject(root);
        const size = new THREE.Vector3();
        box.getSize(size);
        const maxHorizontal = Math.max(size.x, size.z);
        if (maxHorizontal > 0) {
          const factor = MODEL_CONFIG.autoScaleToLengthMeters / maxHorizontal;
          root.scale.multiplyScalar(factor);
          root.updateMatrixWorld(true);
        }
      }

      if (MODEL_CONFIG.autoPlaceOnGround) {
        const box = new THREE.Box3().setFromObject(root);
        const center = new THREE.Vector3();
        box.getCenter(center);
        root.position.x -= center.x;
        root.position.z -= center.z;
        root.position.y -= box.min.y;
        root.updateMatrixWorld(true);
      }

      root.traverse((obj) => {
        if (obj.isMesh) {
          obj.castShadow = true;
          obj.receiveShadow = true;
        }
      });

      scene.add(root);
      const { registry, missingParts, totalMeshCount } = buildPartRegistry(root);

      return {
        isPlaceholder: false,
        loadedUrl: url,
        root,
        animations: gltf.animations || [],
        partRegistry: registry,
        missingParts,
        totalMeshCount,
      };
    } catch (err) {
      console.warn(`[G80 Showroom] Failed loading ${url}:`, err);
    }
  }

  // Model not arrived yet -> build clearly labeled temporary test placeholder
  const placeholderRoot = createTemporaryTestVehicle();
  scene.add(placeholderRoot);
  const { registry, missingParts, totalMeshCount } = buildPartRegistry(placeholderRoot);

  return {
    isPlaceholder: true,
    loadedUrl: null,
    root: placeholderRoot,
    animations: [],
    partRegistry: registry,
    missingParts,
    totalMeshCount,
  };
}
