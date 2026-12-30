let isPlaying = false;
let score = 0;
let baseSpeed = 0.85;
let nitro = 100;
let targetX = 0;
let camMode = 0;
const keys = {};

window.addEventListener("keydown", e => {
  keys[e.code] = true;
  if (e.code === "KeyC") camMode = (camMode + 1) % 2;
});
window.addEventListener("keyup", e => {
  keys[e.code] = false;
});
window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// Procedural WebAudio Engine Sound
let audioCtx, osc;
function startEngineSound() {
  try {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.value = 55;
    gain.gain.value = 0.04;
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
  } catch (e) {}
}

function resetGame() {
  score = 0;
  baseSpeed = 0.85;
  nitro = 100;
  targetX = 0;
  playerCar.position.set(0, 0, 0);
  traffic.forEach((t, i) => {
    t.mesh.position.set(lanes[i % 3], 0, -50 - i * 38);
  });
  isPlaying = true;
  document.getElementById("overlay").style.display = "none";
  if (!audioCtx) startEngineSound();
}

document.getElementById("startBtn").addEventListener("click", resetGame);

function triggerGameOver() {
  isPlaying = false;
  if (osc) osc.frequency.value = 40;
  document.getElementById("titleText").textContent = "CRASHED!";
  document.getElementById("subText").textContent = `Final Score: ${Math.floor(score)} PTS — Ready for another run?`;
  document.getElementById("startBtn").textContent = "↻ PLAY AGAIN";
  document.getElementById("overlay").style.display = "flex";
}

// Main 60 FPS Render Loop
function animate() {
  requestAnimationFrame(animate);

  const boosting = isPlaying && keys["Space"] && nitro > 2;
  const currentSpeed = isPlaying ? (boosting ? baseSpeed * 1.65 : baseSpeed) : 0.25;

  if (isPlaying) {
    if (keys["ArrowLeft"] || keys["KeyA"]) targetX -= 0.16;
    if (keys["ArrowRight"] || keys["KeyD"]) targetX += 0.16;
    targetX = Math.max(-6.4, Math.min(6.4, targetX));

    playerCar.position.x += (targetX - playerCar.position.x) * 0.18;
    playerCar.rotation.z = (playerCar.position.x - targetX) * 0.12;

    if (boosting) {
      nitro = Math.max(0, nitro - 0.55);
      score += 0.6;
    } else {
      nitro = Math.min(100, nitro + 0.12);
      score += 0.25;
    }
    baseSpeed = Math.min(1.85, baseSpeed + 0.00018);

    if (osc) osc.frequency.value = 50 + currentSpeed * 55;

    document.getElementById("scoreVal").textContent = Math.floor(score);
    document.getElementById("speedVal").textContent = Math.floor(currentSpeed * 145);
    document.getElementById("nitroFill").style.width = `${nitro}%`;
  }

  dashes.forEach(d => {
    d.position.z += currentSpeed;
    if (d.position.z > 15) d.position.z -= 230;
  });

  buildings.forEach(b => {
    b.position.z += currentSpeed;
    if (b.position.z > 20) b.position.z -= 250;
  });

  traffic.forEach(t => {
    t.mesh.position.z += (currentSpeed - t.speed);
    if (t.mesh.position.z > 14) {
      t.mesh.position.z = -190 - Math.random() * 40;
      t.mesh.position.x = lanes[Math.floor(Math.random() * 3)];
    }
    if (isPlaying) {
      const dx = Math.abs(playerCar.position.x - t.mesh.position.x);
      const dz = Math.abs(playerCar.position.z - t.mesh.position.z);
      if (dx < 1.55 && dz < 3.55) triggerGameOver();
    }
  });

  orbs.forEach(o => {
    o.rotation.y += 0.06;
    o.position.z += currentSpeed;
    if (o.position.z > 14) {
      o.position.z = -170 - Math.random() * 50;
      o.position.x = lanes[Math.floor(Math.random() * 3)];
    }
    if (isPlaying) {
      const dx = Math.abs(playerCar.position.x - o.position.x);
      const dz = Math.abs(playerCar.position.z - o.position.z);
      if (dx < 1.4 && dz < 2.2) {
        nitro = Math.min(100, nitro + 30);
        score += 50;
        o.position.z = -200;
      }
    }
  });

  if (camMode === 0) {
    camera.position.set(playerCar.position.x * 0.65, 3.4, 6.8);
    camera.lookAt(playerCar.position.x * 0.4, 1.0, -15);
  } else {
    camera.position.set(playerCar.position.x, 1.35, -0.4);
    camera.lookAt(playerCar.position.x, 1.1, -25);
  }

  renderer.render(scene, camera);
}

animate();
