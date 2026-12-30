// Scene, Camera & Renderer Setup
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x060b19);
scene.fog = new THREE.FogExp2(0x060b19, 0.013);

const camera = new THREE.PerspectiveCamera(65, window.innerWidth / window.innerHeight, 0.1, 200);
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
document.body.appendChild(renderer.domElement);

// Studio & Neon Lighting
const ambientLight = new THREE.AmbientLight(0x406090, 1.1);
scene.add(ambientLight);

const dirLight = new THREE.DirectionalLight(0x38bdf8, 1.4);
dirLight.position.set(15, 30, 20);
scene.add(dirLight);

const rimLight = new THREE.PointLight(0xf43f5e, 1.8, 60);
rimLight.position.set(-10, 8, -15);
scene.add(rimLight);

// Highway Road & Neon Side Rails
const road = new THREE.Mesh(
  new THREE.PlaneGeometry(16, 260),
  new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.4, metalness: 0.3 })
);
road.rotation.x = -Math.PI / 2;
road.position.z = -100;
scene.add(road);

const railMat = new THREE.MeshBasicMaterial({ color: 0x00f2fe });
const leftRail = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.6, 260), railMat);
leftRail.position.set(-8.1, 0.3, -100);
const rightRail = leftRail.clone();
rightRail.position.x = 8.1;
scene.add(leftRail, rightRail);

// Moving Road Dashes
const dashes = [];
const dashGeo = new THREE.PlaneGeometry(0.22, 3.5);
const dashMat = new THREE.MeshBasicMaterial({ color: 0x94a3b8 });
for (let z = 10; z > -220; z -= 10) {
  [-2.7, 2.7].forEach(x => {
    const d = new THREE.Mesh(dashGeo, dashMat);
    d.rotation.x = -Math.PI / 2;
    d.position.set(x, 0.02, z);
    scene.add(d);
    dashes.push(d);
  });
}

// 3D City Skyline Buildings
const buildings = [];
const bGeo = new THREE.BoxGeometry(1, 1, 1);
for (let i = 0; i < 60; i++) {
  const h = 8 + Math.random() * 26;
  const w = 3 + Math.random() * 4;
  const bMat = new THREE.MeshStandardMaterial({
    color: 0x0b132b,
    emissive: Math.random() > 0.5 ? 0x0c4a6e : 0x311042,
    emissiveIntensity: 0.45,
    roughness: 0.3
  });
  const mesh = new THREE.Mesh(bGeo, bMat);
  mesh.scale.set(w, h, w);
  const side = i % 2 === 0 ? -1 : 1;
  mesh.position.set(side * (13 + Math.random() * 14), h / 2, -i * 4.2);
  scene.add(mesh);
  buildings.push(mesh);
}

// Detailed 3D Sports Car Builder
function createCar(bodyColor, isPlayer = false) {
  const car = new THREE.Group();

  const body = new THREE.Mesh(
    new THREE.BoxGeometry(1.9, 0.55, 4.1),
    new THREE.MeshStandardMaterial({ color: bodyColor, metalness: 0.65, roughness: 0.25 })
  );
  body.position.y = 0.55;
  car.add(body);

  const cabin = new THREE.Mesh(
    new THREE.BoxGeometry(1.5, 0.48, 2.0),
    new THREE.MeshStandardMaterial({ color: 0x090d16, metalness: 0.9, roughness: 0.1 })
  );
  cabin.position.set(0, 1.0, -0.2);
  car.add(cabin);

  if (isPlayer) {
    const wing = new THREE.Mesh(
      new THREE.BoxGeometry(1.95, 0.1, 0.4),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 0.6 })
    );
    wing.position.set(0, 1.05, 1.85);
    car.add(wing);
  }

  const wGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.28, 16);
  const wMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.8 });
  [[-0.95, 0.38, 1.25], [0.95, 0.38, 1.25], [-0.95, 0.38, -1.25], [0.95, 0.38, -1.25]].forEach(pos => {
    const wheel = new THREE.Mesh(wGeo, wMat);
    wheel.rotation.z = Math.PI / 2;
    wheel.position.set(...pos);
    car.add(wheel);
  });

  const headMat = new THREE.MeshBasicMaterial({ color: 0xe0f2fe });
  const tailMat = new THREE.MeshBasicMaterial({ color: 0xff1e56 });
  [-0.65, 0.65].forEach(x => {
    const hl = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.14, 0.1), headMat);
    hl.position.set(x, 0.58, -2.06);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.1), tailMat);
    tl.position.set(x, 0.6, 2.06);
    car.add(hl, tl);
  });

  return car;
}

const playerCar = createCar(0x0ea5e9, true);
scene.add(playerCar);

const lanes = [-5.2, 0, 5.2];
const traffic = [];
const trafficColors = [0xef4444, 0xf59e0b, 0x10b981, 0x8b5cf6, 0xec4899];

for (let i = 0; i < 6; i++) {
  const tCar = createCar(trafficColors[i % trafficColors.length], false);
  tCar.position.set(lanes[i % 3], 0, -45 - i * 36);
  scene.add(tCar);
  traffic.push({ mesh: tCar, speed: 0.35 + Math.random() * 0.25 });
}

const orbs = [];
const orbGeo = new THREE.OctahedronGeometry(0.55, 0);
const orbMat = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
for (let i = 0; i < 4; i++) {
  const orb = new THREE.Mesh(orbGeo, orbMat);
  orb.position.set(lanes[Math.floor(Math.random() * 3)], 0.9, -60 - i * 50);
  scene.add(orb);
  orbs.push(orb);
}
