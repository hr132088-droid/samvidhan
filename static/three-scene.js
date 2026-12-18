/* ═══════════════════════════════════════════════
   Samvidhan Saathi — 3D Scroll-Transition Frontend
   Design language: constitutional chamber · depth · Indian palette
   ═══════════════════════════════════════════════ */
(() => {
  'use strict';

  // ── Dependencies (guaranteed by index.html CDN scripts) ──
  // Three.js loaded via: <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/0.160.0/three.min.js" defer>
  // GSAP loaded via:    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js" defer>
  // ScrollTrigger loaded via: <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js" defer>

  /* ── Section Definitions ────────────────────────────────────────────── */
  const SECTIONS = [
    {
      id: 'hero',
      title: 'Hero',
      // Hero text + form is already in index.html
    },
    {
      id: 'how-agent',
      title: 'How the Agent Works',
      // Pipeline trace section
    },
    {
      id: 'live-chat',
      title: 'Live Chat & Trace',
      // Chat results area
    },
    {
      id: 'explore',
      title: 'Explore Articles',
      // Explore articles grid
    }
  ];

  /* ── Three.js Core Objects ──────────────────────────────────────────── */
  let camera, scene, renderer;
  let rafId = null;
  const controls = {    // State tracked per section
      section: 'hero',
      cameraZ: 2,
      rotation: { x: 0, y: 0 }
    };

  /* ── Init Three.js Scene ───────────────────────────────────────────── */
  const initThree = () => {
    // Create renderer
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setClearColor(0x000000, 0);

    // Append canvas to body (NOT to a parent — we create our own container)
    const canvas = renderer.domElement;
    canvas.style.position = 'fixed';
    canvas.style.top = 0;
    canvas.style.left = 0;
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    canvas.style.zIndex = -1;
    canvas.style.pointerEvents = 'none';
    document.body.appendChild(canvas);

    // Create camera
    camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 0, 2);

    // Create scene
    scene = new THREE.Scene();

    // Add a subtle ambient light
    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x444444, 0.5);
    hemiLight.position.set(0, 100, 50);
    scene.add(hemiLight);

    // Add a directional light
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.6);
    dirLight.position.set(10, 10, 10);
    scene.add(dirLight);

    // Add a glowing "constitutional pillar" at center
    const pillarGeometry = new THREE.CylinderGeometry(0.3, 0.5, 2, 32);
    const pillarMaterial = new THREE.MeshStandardMaterial({
      color: 0xgold,
      roughness: 0.2,
      metalness: 0.8
    });
    const pillar = new THREE.Mesh(pillarGeometry, pillarMaterial);
    pillar.position.set(0, 1, 0);
    pillar.rotation.x = -Math.PI / 2;
    scene.add(pillar);

    // Add golden parchment-like plane
    const planeGeometry = new THREE.PlaneGeometry(8, 6);
    const planeMaterial = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.5,
      metalness: 0.1,
      transparent: true,
      opacity: 0.6
    });
    const plane = new THREE.Mesh(planeGeometry, planeMaterial);
    plane.rotation.x = -Math.PI / 2;
    plane.position.set(0, -0.5, 0);
    scene.add(plane);

    // Add floating golden nodes (Ashoka-inspired)
    const nodeCount = 20;
    for (let i = 0; i < nodeCount; i++) {
      const nodeGeometry = new THREE.SphereGeometry(0.1 + Math.random() * 0.2, 12, 12);
      const nodeMaterial = new THREE.MeshStandardMaterial({
        color: 0xffd700,
        emissive: 0xffd700,
        emissiveIntensity: 0.3 + Math.random() * 0.2,
        roughness: 0.6,
        metalness: 0.1
      });
      const node = new THREE.Mesh(nodeGeometry, nodeMaterial);
      const radius = 3 + Math.random() * 4;
      const theta = (i / nodeCount) * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      node.position.set(
        radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.cos(phi),
        radius * Math.sin(phi) * Math.sin(theta)
      );
      node.userData.speed = 0.02 + Math.random() * 0.03;
      node.userData.axis = new THREE.Vector3(
        Math.random() - 0.5,
        Math.random() - 0.5,
        Math.random() - 0.5
      ).normalize();
      scene.add(node);
    }

    // Add subtle floor
    const floorGeometry = new THREE.PlaneGeometry(20, 20);
    const floorMaterial = new THREE.MeshStandardMaterial({
      color: 0x202020,
      roughness: 0.8,
      metalness: 0.0
    });
    const floor = new THREE.Mesh(floorGeometry, floorMaterial);
    floor.rotation.x = -Math.PI / 2;
    floor.position.set(0, -0.01, 0);
    scene.add(floor);

    return { renderer, camera, scene };
  };

  /* ── GSAP ScrollTrigger Section Transitions ──────────────────────────── */
  const initScrollTrigger = () => {
    // Markers for each section
    SECTIONS.forEach((section, idx) => {
      const marker = document.createElement('div');
      marker.className = 'scroll-marker';
      marker.dataset.section = section.id;
      marker.style.position = 'absolute';
      marker.style.top = 0;
      marker.style.left = 0;
      marker.style.width = '100%';
      marker.style.height = '100%';
      marker.style.pointerEvents = 'none';
      marker.style.zIndex = 100;
      marker.innerHTML = `<div class="marker-inner" style="position: relative; height: 100%; display: flex; align-items: center; justify-content: center; color: var(--text); font-size: .8rem;">${section.title}</div>`;
      document.body.appendChild(marker);
    });

    // Initialize ScrollTrigger after markers are in DOM
    gsap.registerPlugin(ScrollTrigger);

    // Create ScrollTrigger for each section
    ScrollTrigger.destroy(); // clear any existing

    SECTIONS.forEach((section, idx) => {
      const startY = idx * innerHeight;
      const endY = (idx + 1) * innerHeight - 1;

      ScrollTrigger.create({
        start: `top+=${startY} top`,
        end: `top+=${endY} top`,
        onEnter: () => onSectionEnter(section.id),
        onEnterBack: () => onSectionEnter(section.id),
        onLeave: () => onSectionLeave(section.id),
        onLeaveBack: () => onSectionLeave(section.id),
        onUpdate: (self) => {
          // Progress-based camera/lighting adjustments
          const progress = self.progress;
          updateCameraForSection(section.id, progress);
        }
      });
    });

    // Initial section
    onSectionEnter('hero');
  };

  /* ── Section Enter Handler ─────────────────────────────────────────── */
  const onSectionEnter = (sectionId) => {
    controls.section = sectionId;

    // Update body class for theme/mood signaling
    document.body.classList.remove('section-hero', 'section-how-agent', 'section-live-chat', 'section-explore');
    document.body.classList.add(`section-${sectionId}`);

    // Emit custom event for app.js to react to
    const event = new CustomEvent('sectionChange', { detail: { section: sectionId } });
    window.dispatchEvent(event);
  };

  /* ── Update Camera + Lighting for Section ──────────────────────────── */
  const updateCameraForSection = (sectionId, progress = 0) => {
    const targetZ = {
      hero: 2,
      'how-agent': 1.8,
      'live-chat': 1.5,
      explore: 1.2
    }[sectionId] || 2;

  }

  /* ── Animation Loop ──────────────────────────────────────────────────── */
  const animate = () => {
    rafId = requestAnimationFrame(animate);

    // Rotate pillar slowly
    if (scene && scene.children) {
      scene.children.forEach(child => {
        if (child.isMesh && child.userData && child.userData.speed) {
          child.rotation.x += child.userData.speed;
          child.rotation.y += child.userData.speed;
        }
      });
    }

    // Gentle camera orbit based on active section
    if (camera) {
      const t = performance.now() * 0.0005;
      camera.position.x = Math.sin(t) * controls.cameraZ * 0.3;
      camera.position.y = Math.cos(t * 0.7) * controls.cameraZ * 0.2;
      camera.lookAt(0, 0, 0);
    }

    if (renderer && scene) {
      renderer.render(scene, camera);
    }
  };

  /* ── Resize Handler ──────────────────────────────────────────────────── */
  const handleResize = () => {
    if (renderer) {
      renderer.setSize(window.innerWidth, window.innerHeight);
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
    }
  };

  /* ── Startup ─────────────────────────────────────────────────────────── */
  const init = () => {
    const { renderer, camera, scene } = initThree();
    handleResize();

    // Initialize ScrollTrigger after Three.js is ready
    initScrollTrigger();

    // Start animation loop
    animate();

    // Event listeners
    window.addEventListener('resize', handleResize);
  };

  // Start when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();