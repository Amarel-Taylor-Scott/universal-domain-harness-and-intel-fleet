// Drop-in ES module recreating the source video scene from reconstructed_surface.gltf
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export function mountRecreatedScene(container, gltfUrl = './reconstructed_surface.gltf') {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth || 1280, container.clientHeight || 720);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#ee80f1');
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(48, (container.clientWidth || 1280) / (container.clientHeight || 720), 0.1, 100);
  camera.position.set(2.8, 2.6, 4.8);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.target.set(0, 0.55, 0);

  const keyLight = new THREE.DirectionalLight('#068008', 2.4);
  keyLight.position.set(-0.96, 3.876, 0.232);
  keyLight.castShadow = true;
  scene.add(keyLight);
  scene.add(new THREE.HemisphereLight('#ee80f1', '#141824', 0.8));

  const loader = new GLTFLoader();
  loader.load(gltfUrl, (gltf) => {
    gltf.scene.traverse((obj) => {
      if (obj.isMesh) { obj.castShadow = true; obj.receiveShadow = true; }
    });
    scene.add(gltf.scene);
  });

  const drift = {"pan_x": -0.1922, "tilt_y": 0.0236, "motion_intensity": 0.131};
  let rafId = 0;
  function animate(now) {
    rafId = requestAnimationFrame(animate);
    const t = now * 0.001;
    camera.position.x = Math.sin(0.5 + Math.sin(t * 0.4) * 0.35 + drift.pan_x) * 5.2;
    controls.update();
    renderer.render(scene, camera);
  }
  animate(0);
  return () => { cancelAnimationFrame(rafId); renderer.dispose(); };
}
