/**
 * Genesis G80 2026 Interactive Web Showroom — Central Configuration
 *
 * When Claude's final Blender model is ready:
 * 1. Export as GLB and save to: G80_Showroom/public/models/G80_2026.glb
 * 2. If object names or orientation differ, update ONLY this file.
 */

export const VEHICLE_INFO = {
  brand: 'Genesis',
  model: 'G80 2026',
  trim: '2.5 Turbo Standard (Base)',
  dimensionsText: '5,005 × 1,925 × 1,465 mm',
  wheelbaseText: '3,010 mm',
};

export const MODEL_CONFIG = {
  // Primary Vite public path + fallback static-server path
  urlCandidates: ['./models/G80_2026.glb', './public/models/G80_2026.glb'],

  // Optional transform adjustments when integrating final GLB
  modelRotationDeg: [0, 0, 0], // e.g., [0, -90, 0] if GLB forward is +Z instead of +X
  autoPlaceOnGround: true,     // Places model bounding box bottom cleanly at y = 0
  autoScaleToLengthMeters: null, // Set to 5.005 if exported in wrong scale (e.g. mm)

  // Expected object names (primary name + optional fallback aliases)
  objectMapping: {
    Body: ['Body', 'G80_Body_Blockout', 'Vehicle_Body'],
    Hood: ['Hood', 'Bonnet'],
    Trunk: ['Trunk', 'Boot'],
    Door_FL: ['Door_FL', 'PIVOT_FL'],
    Door_FR: ['Door_FR', 'PIVOT_FR'],
    Door_RL: ['Door_RL', 'PIVOT_RL'],
    Door_RR: ['Door_RR', 'PIVOT_RR'],
    Wheel_FL: ['Wheel_FL'],
    Wheel_FR: ['Wheel_FR'],
    Wheel_RL: ['Wheel_RL'],
    Wheel_RR: ['Wheel_RR'],
    Interior: ['Interior'],
    Dashboard: ['Dashboard'],
    Steering_Wheel: ['Steering_Wheel'],
    Seat_FL: ['Seat_FL'],
    Seat_FR: ['Seat_FR'],
    Seat_RL: ['Seat_RL', 'Seat_Rear_Bench'],
    Seat_RR: ['Seat_RR', 'Seat_Rear_Bench'],
  },
};

/**
 * Door control configuration.
 * - Uses GLB AnimationClips first if present.
 * - Falls back to direct Three.js node pivot rotation if clips are absent.
 * - Final hinge axis/direction should be verified once Claude's GLB arrives.
 */
export const DOOR_CONFIG = {
  preferAnimationClips: true,
  animationDurationSec: 0.75,
  // Optional explicit clip name mapping per door, or single timeline clip name
  clipNames: {
    FL: ['Door_FL_Open', 'Door_FLAction'],
    FR: ['Door_FR_Open', 'Door_FRAction'],
    RL: ['Door_RL_Open', 'Door_RLAction'],
    RR: ['Door_RR_Open', 'Door_RRAction'],
  },
  // Fallback direct pivot settings (Three.js +Y up corresponds to Blender +Z up)
  doors: {
    FL: {
      objectKey: 'Door_FL',
      label: '운전석 앞문',
      axis: 'y',
      openAngleDeg: 65,
      openDirection: -1, // Verify against final GLB hinge orientation
    },
    FR: {
      objectKey: 'Door_FR',
      label: '조수석 앞문',
      axis: 'y',
      openAngleDeg: 65,
      openDirection: 1,
    },
    RL: {
      objectKey: 'Door_RL',
      label: '좌측 뒷문',
      axis: 'y',
      openAngleDeg: 68,
      openDirection: -1,
    },
    RR: {
      objectKey: 'Door_RR',
      label: '우측 뒷문',
      axis: 'y',
      openAngleDeg: 68,
      openDirection: 1,
    },
  },
};

/**
 * Camera presets in Three.js coordinates (+X Front, +Y Up, -Z Left).
 */
export const CAMERA_PRESETS = {
  front34: {
    label: '전면 3/4',
    position: [4.35, 1.78, -3.85],
    target: [0.15, 0.72, 0.0],
    fov: 38,
    isInterior: false,
  },
  front: {
    label: '전면',
    position: [6.2, 1.15, 0.0],
    target: [0.0, 0.72, 0.0],
    fov: 34,
    isInterior: false,
  },
  rear: {
    label: '후면',
    position: [-6.2, 1.18, 0.0],
    target: [0.0, 0.75, 0.0],
    fov: 34,
    isInterior: false,
  },
  left: {
    label: '좌측',
    position: [0.0, 1.15, -6.5],
    target: [0.0, 0.72, 0.0],
    fov: 34,
    isInterior: false,
  },
  right: {
    label: '우측',
    position: [0.0, 1.15, 6.5],
    target: [0.0, 0.72, 0.0],
    fov: 34,
    isInterior: false,
  },
  interior: {
    label: '실내 전체',
    position: [-0.72, 1.18, 0.0],
    target: [0.65, 0.85, 0.0],
    fov: 58,
    isInterior: true,
  },
  driverSeat: {
    label: '운전석',
    position: [-0.22, 1.16, -0.38],
    target: [0.65, 0.88, -0.36],
    fov: 56,
    isInterior: true,
  },
  passengerSeat: {
    label: '조수석',
    position: [-0.22, 1.16, 0.38],
    target: [0.65, 0.88, 0.36],
    fov: 56,
    isInterior: true,
  },
  rearSeat: {
    label: '뒷좌석',
    position: [-0.82, 1.15, 0.0],
    target: [0.45, 0.86, 0.0],
    fov: 60,
    isInterior: true,
  },
};
