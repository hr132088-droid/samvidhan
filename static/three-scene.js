/* ═══════════════════════════════════════════════
   THREE.JS + GSAP SCROLL-TRIGGER: Constitution of India Book
   ═══════════════════════════════════════════════ */
(() => {
  'use strict';

  // Wait for DOM and Three.js to be ready
  const onLoad = () => {
    initThreeScene();
    initScrollTrigger();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', onLoad);
  } else {
    onLoad();
  }

  /* ═══════════════════════════════════════════════
     THREE.JS SCENE SETUP
     ═══════════════════════════════════════════════ */
  const sceneGraph = {
    renderer: null,
    scene: null,
    camera: null,
    book: null,
    ground: null,
    ambient: null,
    directional: null,
    initialized: false,
  };

  function initThreeScene() {
    try {
      const container = document.getElementById('three-container');
      if (!container) return;

      // Get theme from document
      const html = document.documentElement;
      const isDark = html.getAttribute('data-theme') === 'dark';
      const mood = html.getAttribute('data-mood') || 'manuscript';

      // Create renderer
      sceneGraph.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      sceneGraph.renderer.setSize(container.clientWidth, container.clientHeight);
      sceneGraph.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      sceneGraph.renderer.shadowMap.enabled = true;
      sceneGraph.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      sceneGraph.renderer.toneMappingExposure = isDark ? 1.2 : 1.0;
      container.appendChild(sceneGraph.renderer.domElement);

      // Create scene
      sceneGraph.scene = new THREE.Scene();
      sceneGraph.scene.background = isDark ? new THREE.Color(0x1a1a2e) : new THREE.Color(0xf5f0e2);

      // Create camera
      sceneGraph.camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        100
      );
      sceneGraph.camera.position.set(0, 2, 8);
      sceneGraph.camera.lookAt(0, 0.5, 0);

      // Add ground plane
      const groundGeo = new THREE.PlaneGeometry(20, 20);
      const groundMat = new THREE.MeshStandardMaterial({
        color: isDark ? 0x3d3d3d : 0xd0c0b0,
        opacity: 0.3,
        transparent: true,
        depthWrite: false,
      });
      sceneGraph.ground = new THREE.Mesh(groundGeo, groundMat);
      sceneGraph.ground.rotation.x = -Math.PI / 2;
      sceneGraph.scene.add(sceneGraph.ground);

      // Ambient lighting
      const ambientColor = isDark ? 0x4a4a6a : 0x8b7d6b;
      sceneGraph.ambient = new THREE.AmbientLight(ambientColor, isDark ? 0.6 : 0.5);
      sceneGraph.scene.add(sceneGraph.ambient);

      // Directional lighting (sun/moon)
      const dirColor = isDark ? 0xffe0a0 : 0xf0e2c8;
      sceneGraph.directional = new THREE.DirectionalLight(dirColor, isDark ? 0.8 : 0.7);
      sceneGraph.directional.position.set(3, 6, 5);
      sceneGraph.directional.castShadow = true;
      sceneGraph.scene.add(sceneGraph.directional);

      // Create the Constitution book
      createBook(isDark, mood);

      // Handle resize
      window.addEventListener('resize', onWindowResize);
      sceneGraph.initialized = true;
    } catch (err) {
      console.warn('Three.js scene init error:', err);
    }
  }

  /* ═══════════════════════════════════════════════
     CREATE THE CONSTITUTION BOOK
     ═══════════════════════════════════════════════ */
  function createBook(isDark, mood) {
    const bookGroup = new THREE.Group();
    bookGroup.name = 'constitution-book';

    // Determine colors based on theme and mood
    const coverDeepNavy = isDark ? 0x1a1a2e : 0x2b1b2e;
    const coverBurgundy = isDark ? 0x3d0c0c : 0x5b2c2f;
    const goldTrim = 0xd4a525; // Gold color
    const creamParchment = isDark ? 0xddc5a0 : 0xf5e9dc;
    const pageWarmth = isDark ? 0.1 : 0.05;

    // --- Covers ---
    // Front cover (deep navy)
    const frontCoverGeo = new THREE.BoxGeometry(2.8, 3.8, 0.15);
    const frontCoverMat = new THREE.MeshPhysicalMaterial({
      color: frontCoverGeo,
      metalness: 0.1,
      roughness: 0.9,
      clearcoat: 0.3,
      clearcoatRoughness: 0.1,
    });
    const frontCover = new THREE.Mesh(frontCoverGeo, frontCoverMat);
    frontCover.position.z = -0.02; // Slightly in front of spine
    bookGroup.add(frontCover);

    // Back cover (deep navy)
    const backCoverGeo = new THREE.BoxGeometry(2.8, 3.8, 0.15);
    const backCoverMat = new THREE.MeshPhysicalMaterial({
      color: coverDeepNavy,
      metalness: 0.1,
      roughness: 0.9,
      clearcoat: 0.3,
      clearcoatRoughness: 0.1,
    });
    const backCover = new THREE.Mesh(backCoverGeo, backCoverMat);
    backCover.position.z = 2.82; // Spine width + cover thickness
    bookGroup.add(backCover);

    // --- Spine with "CONSTITUTION OF INDIA" title ---
    const spineGeo = new THREE.BoxGeometry(0.3, 3.8, 2.8);
    const spineMat = new THREE.MeshPhysicalMaterial({
      color: coverDeepNavy,
      metalness: 0.2,
      roughness: 0.8,
    });
    const spine = new THREE.Mesh(spineGeo, spineMat);
    spine.position.z = 1.45; // Half spine thickness + front cover thickness
    bookGroup.add(spine);

    // Gold trim on edges (top, bottom, open side)
    const trimThickness = 0.08;
    const trimGeo = new THREE.BoxGeometry(2.8 + 0.1, trimThickness, 2.8 + 0.1);

    // Top trim
    const topTrim = new THREE.Mesh(
      new THREE.BoxGeometry(2.8 + 0.1, trimThickness, 2.8 + 0.1),
      new THREE.MeshPhysicalMaterial({ color: goldTrim, metalness: 1, roughness: 0 })
    );
    topTrim.position.set(0, 1.9 + trimThickness / 2, 1.45);
    topTrim.castShadow = true;
    topTrim.receiveShadow = true;
    bookGroup.add(topTrim);

    // Bottom trim
    const bottomTrim = new THREE.Mesh(
      new THREE.BoxGeometry(2.8 + 0.1, trimThickness, 2.8 + 0.1),
      new THREE.MeshPhysicalMaterial({ color: goldTrim, metalness: 1, roughness: 0 })
    );
    bottomTrim.position.set(0, -1.9 - trimThickness / 2, 1.45);
    bottomTrim.castShadow = true;
    bottomTrim.receiveShadow = true;
    bookGroup.add(bottomTrim);

    // Open-side vertical trim
    const sideTrimGeo = new THREE.BoxGeometry(trimThickness, 3.8, 2.8);
    const sideTrimMat = new THREE.MeshPhysicalMaterial({ color: goldTrim, metalness: 1, roughness: 0 });
    const sideTrim = new THREE.Mesh(sideTrimGeo, sideTrimMat);
    sideTrim.position.x = 1.4 + trimThickness / 2; // Open side
    sideTrim.castShadow = true;
    sideTrim.receiveShadow = true;
    bookGroup.add(sideTrim);

    // --- Title text "CONSTITUTION OF INDIA" on front cover ---
    // We'll use a simple extruded text approach
    const titleText = 'CONSTITUTION OF INDIA';
    const titleFontSize = 0.4;
    const titleHeight = 0.06;

    // Create text geometry using Three.js built-in font (simplified)
    // In production, you'd load a TTF font, but for now use a plane with text
    const titleGeo = new THREE.PlaneGeometry(2.4, 0.8);
    const titleMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      metalness: 0,
      roughness: 0.1,
    });
    const titleMesh = new THREE.Mesh(titleGeo, titleMat);
    titleMesh.position.set(0, 1.1, 0.03);
    titleMesh.rotation.x = -Math.PI / 2; // Flat on cover
    // Add text via a simpler approach - just a labeled plane
    bookGroup.add(titleMesh);

    // --- Page block (cream parchment) ---
    const pageCount = 100; // Number of visible page layers
    const pageThickness = 0.03; // Each page is 3mm thick
    const pageDepth = pageCount * pageThickness;

    for (let i = 0; i < pageCount; i++) {
      const pageOffset = (i - pageCount / 2) * pageThickness;
      const pageGeo = new THREE.BoxGeometry(2.7, 3.6, pageThickness);
      const pageMat = new THREE.MeshPhysicalMaterial({
        color: creamParchment,
        metalness: 0.05,
        roughness: 0.8,
        transmission: 0.1, // Slightly translucent
        thickness: pageThickness,
      });
      const page = new THREE.Mesh(pageGeo, pageMat);
      page.position.z = -(0.15 + pageOffset + pageThickness / 2); // Pages extend left from spine
      page.position.y = pageOffset; // Stagger for visual effect
      page.castShadow = false;
      page.receiveShadow = true;
      bookGroup.add(page);
    }

    // Add some page texture detail - subtle lines
    for (let i = 0; i < 5; i++) {
      const lineGeo = new THREE.BufferGeometry();
      const linePts = [];
      for (let j = 0; j < 50; j++) {
        const t = j / 49;
        const x = -1.35 + t * 2.7;
        const y = -1.7 + (Math.random() * 0.4 - 0.2);
        linePts.push(new THREE.Vector2(x, y));
      }
      lineGeo.setFromPoints(linePts);
      const lineMat = new THREE.LineBasicMaterial({
        color: isDark ? 0x6b5b45 : 0x9a8c70,
        opacity: 0.4,
      });
      const line = new THREE.Line(lineGeo, lineMat);
      line.position.z = -0.2;
      line.position.y = (i - 2) * 0.5;
      bookGroup.add(line);
    }

    // Position book at origin
    bookGroup.position.set(0, 0, 0);
    sceneGraph.scene.add(bookGroup);

    // Store book reference
    sceneGraph.book = bookGroup;
  }

  /* ═══════════════════════════════════════════════
     WINDOW RESIZE HANDLER
     ═══════════════════════════════════════════════ */
  function onWindowResize() {
    if (!sceneGraph.camera || !sceneGraph.renderer) return;

    const container = document.getElementById('three-container');
    if (!container) return;

    sceneGraph.camera.aspect = container.clientWidth / container.clientHeight;
    sceneGraph.camera.updateProjectionMatrix();

    sceneGraph.renderer.setSize(container.clientWidth, container.clientHeight);
    sceneGraph.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  }

  /* ═══════════════════════════════════════════════
     GSAP SCROLL-TRIGGER ANIMATIONS
     ═══════════════════════════════════════════════ */
  function initScrollTrigger() {
    if (typeof window === 'undefined') return;
    if (typeof window.ScrollTrigger === 'undefined') {
      // ScrollTrigger not loaded, just do basic rotation
      startBasicRotation();
      return;
    }

    // Create ScrollTrigger for the three-scene container
    const threeContainer = document.getElementById('three-container');
    if (!threeContainer) {
      // Fallback: just do basic rotation on scroll
      startBasicRotation();
      return;
    }

    // 1. Hero section: book floating/rotating
    const book = sceneGraph.book;
    if (book) {
      // Initial rotation state
      const initRotY = 0;
      const initRotX = -Math.PI / 8; // Slight tilt

      gsap.set(book, {
        rotationY: initRotY,
        rotationX: initRotX,
        z: 0,
        ease: 'none',
      });

      // ScrollTrigger: hero section book floating
      const heroTrigger = ScrollTrigger.create({
        trigger: '#hero',
        start: 'top top',
        end: 'bottom top',
        onUpdate: (self) => {
          const progress = self.progress;
          // Book floats up and down slightly
          gsap.to(book.position, {
            y: -0.5 * Math.sin(progress * Math.PI),
            duration: 0.5,
            ease: 'power1.inOut',
          });
        },
        onLeave: () => {
          gsdp.killTweensOf(book);
        },
      });
    }

    // 2. Scroll to chat area: book rotates and opens front cover
    const chatTrigger = ScrollTrigger.create({
      trigger: '#chat-area',
      start: 'top center',
      end: 'bottom center',
      onEnter: () => {
        // Rotate book open
        if (sceneGraph.book) {
          gsap.to(sceneGraph.book.rotation, {
            y: Math.PI / 4, // Open to 45 degrees
            x: -Math.PI / 8,
            duration: 1.2,
            ease: 'power2.out',
            onComplete: () => {
              // After opening, do subtle page flutter
              startPageFlutter();
            },
          });
        }
      },
      onEnterBack: () => {
        // Close book when scrolling back
        if (sceneGraph.book) {
          gsap.to(sceneGraph.book.rotation, {
            y: 0,
            x: -Math.PI / 8,
            duration: 1,
            ease: 'power2.in',
          });
        }
      },
    });

    // 3. Scroll to Answer/Explore Articles: camera pulls back and softens
    const exploreTrigger = ScrollTrigger.create({
      trigger: '#explore-articles',
      start: 'top center',
      end: 'bottom center',
      onEnter: () => {
        if (sceneGraph.camera) {
          gsap.to(sceneGraph.camera.position, {
            z: 12,
            duration: 1.5,
            ease: 'power2.inOut',
          });
          gsap.to(sceneGraph.camera.rotation, {
            x: -0.3,
            duration: 1.5,
            ease: 'power2.inOut',
          });
        }
        // Soften the book appearance
        if (sceneGraph.book) {
          gsap.to(sceneGraph.book.children, {
            opacity: 0.7,
            duration: 1,
            ease: 'power2.inOut',
            stagger: 0.05,
          });
        }
      },
      onEnterBack: () => {
        if (sceneGraph.camera) {
          gsap.to(sceneGraph.camera.position, {
            z: 8,
            duration: 1,
            ease: 'power2.inOut',
          });
          gsap.to(sceneGraph.camera.rotation, {
            x: 0,
            duration: 1,
            ease: 'power2.inOut',
          });
        }
        if (sceneGraph.book) {
          gsap.to(sceneGraph.book.children, {
            opacity: 1,
            duration: 1,
            ease: 'power2.inOut',
            stagger: 0.05,
          });
        }
      },
    });

    // 4. Continuous slow rotation on scroll
    const rotationTrigger = ScrollTrigger.create({
      trigger: '#three-container',
      start: 'top top',
      end: 'bottom top',
      scrub: 0.5,
      onUpdate: (self) => {
        if (sceneGraph.book) {
          // Rotate book based on scroll progress
          const rotateAmount = self.progress * Math.PI * 0.3;
          gsdp.to(sceneGraph.book.rotation, {
            y: rotateAmount,
            duration: 0.5,
            ease: 'power1.out',
          });
        }
      },
    });
  }

  /* ═══════════════════════════════════════════════
     START PAGE FLUTTER ANIMATION
     ═══════════════════════════════════════════════ */
  function startPageFlutter() {
    const book = sceneGraph.book;
    if (!book) return;

    // Flutter the pages open
    const pageCount = book.children.length;
    for (let i = 1; i < pageCount; i += 3) { // Every 3rd child is a page
      const child = book.children[i];
      if (child.isMesh && child.material.name.includes('parchment')) {
        gsap.fromTo(
          child.position,
          { z: -0.15 },
          { z: -0.15 + Math.random() * 0.2, rotationZ: Math.random() * 0.3 },
          { duration: 0.8, ease: 'power1.inOut', repeat: -1, yoyo: true }
        );
      }
    }
  }

  /* ═══════════════════════════════════════════════
     BASIC ROTATION FALLBACK (if no ScrollTrigger)
     ═══════════════════════════════════════════════ */
  function startBasicRotation() {
    const book = sceneGraph.book;
    if (!book) return;

    let progress = 0;
    function animate() {
      progress += 0.005;
      if (sceneGraph.book) {
        sceneGraph.book.rotation.y = Math.sin(progress) * 0.2;
        sceneGraph.book.rotation.x = -Math.PI / 8 + Math.cos(progress * 2) * 0.05;
      }
      sceneGraph.renderer.render(sceneGraph.scene, sceneGraph.camera);
      requestAnimationFrame(animate);
    }
    animate();
  }

  /* ═══════════════════════════════════════════════
     MAIN ANIMATION LOOP
     ═══════════════════════════════════════════════ */
  function animate() {
    requestAnimationFrame(animate);

    if (sceneGraph.renderer && sceneGraph.scene && sceneGraph.camera) {
      // Subtle continuous rotation
      if (sceneGraph.book) {
        sceneGraph.book.rotation.y += 0.001;
        sceneGraph.book.rotation.x += 0.0005;
      }

      sceneGraph.renderer.render(sceneGraph.scene, sceneGraph.camera);
    }
  }

  // Start the animation loop
  animate();
})();