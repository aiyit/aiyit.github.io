import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

/**
 * Create and configure the luxury dark showroom Three.js scene, renderer, lighting, and floor.
 */
export function createShowroomScene(container) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x07090d);
  scene.fog = new THREE.FogExp2(0x07090d, 0.038);

  const width = container.clientWidth || window.innerWidth;
  const height = container.clientHeight || window.innerHeight;

  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(width, height);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  // Studio reflection environment (metallic paint, chrome, glass reflections)
  const pmremGenerator = new THREE.PMREMGenerator(renderer);
  const envTexture = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTexture;
  scene.environmentIntensity = 0.72;
  pmremGenerator.dispose();

  // Studio Three-Point + Overhead Showroom Lighting
  const hemiLight = new THREE.HemisphereLight(0xdce4f2, 0x10131a, 0.45);
  scene.add(hemiLight);

  const keyLight = new THREE.DirectionalLight(0xffffff, 2.1);
  keyLight.position.set(5.5, 8.5, -4.5);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(2048, 2048);
  keyLight.shadow.camera.near = 1.0;
  keyLight.shadow.camera.far = 22.0;
  const shadowExtent = 4.2;
  keyLight.shadow.camera.left = -shadowExtent;
  keyLight.shadow.camera.right = shadowExtent;
  keyLight.shadow.camera.top = shadowExtent;
  keyLight.shadow.camera.bottom = -shadowExtent;
  keyLight.shadow.bias = -0.0004;
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0xb9cbe8, 1.15);
  rimLight.position.set(-6.0, 4.5, 5.5);
  scene.add(rimLight);

  const frontFill = new THREE.SpotLight(0xfff6ea, 18.0, 18.0, Math.PI * 0.28, 0.65, 1.5);
  frontFill.position.set(6.8, 3.2, -2.5);
  scene.add(frontFill);

  // Dark showroom floor & subtle brushed silver turntable ring
  const floorGeo = new THREE.CircleGeometry(28, 72);
  floorGeo.rotateX(-Math.PI / 2);
  const floorMat = new THREE.MeshStandardMaterial({
    color: 0x0b0e14,
    roughness: 0.42,
    metalness: 0.35,
  });
  const floor = new THREE.Mesh(floorGeo, floorMat);
  floor.receiveShadow = true;
  scene.add(floor);

  const ringGeo = new THREE.RingGeometry(3.22, 3.255, 96);
  ringGeo.rotateX(-Math.PI / 2);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0x8f9aa8,
    transparent: true,
    opacity: 0.24,
  });
  const turntableRing = new THREE.Mesh(ringGeo, ringMat);
  turntableRing.position.y = 0.002;
  scene.add(turntableRing);

  const innerRingGeo = new THREE.RingGeometry(2.85, 2.86, 96);
  innerRingGeo.rotateX(-Math.PI / 2);
  const innerRingMat = new THREE.MeshBasicMaterial({
    color: 0xc9b49a,
    transparent: true,
    opacity: 0.14,
  });
  const innerRing = new THREE.Mesh(innerRingGeo, innerRingMat);
  innerRing.position.y = 0.002;
  scene.add(innerRing);

  return {
    scene,
    renderer,
    dispose() {
      envTexture.dispose();
      renderer.dispose();
    },
  };
}
