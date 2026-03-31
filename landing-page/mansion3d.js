/**
 * ═══════════════════════════════════════════════════════════════
 * STRIKER LUXURY REAL ESTATE — 3D Mansion Deconstruction Engine
 * ═══════════════════════════════════════════════════════════════
 *
 * Architecture:
 * - Uses Three.js to render a procedural luxury mansion
 * - Mansion is composed of discrete architectural layers:
 *     Layer 0: Exterior shell (roof, facade, windows)
 *     Layer 1: Structural frame (beams, columns, foundation)
 *     Layer 2: Room volumes (individual room boxes)
 *     Layer 3: Interior details (furniture silhouettes, fixtures)
 *
 * - Scroll position (0→1) maps to deconstruction progress
 * - Each layer separates along Y-axis with eased offsets
 * - Camera orbit + zoom responds to active layer
 * - Clicking a deconstructed room triggers "fly-in" camera animation
 */

class MansionDeconstructor {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;

    // State
    this.deconstructionProgress = 0;  // 0 = assembled, 1 = fully exploded
    this.activeLayer = 'exterior';
    this.isAnimating = false;
    this.flyInTarget = null;
    this.mouseX = 0;
    this.mouseY = 0;

    // Layer groups
    this.layers = {
      exterior: null,
      structure: null,
      rooms: null,
      interior: null,
    };

    // Room metadata for fly-in
    this.roomTargets = [];

    this.init();
    this.buildMansion();
    this.addLighting();
    this.animate();
    this.bindEvents();
  }

  init() {
    // Scene
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.FogExp2(0x0a0a0f, 0.015);

    // Camera
    this.camera = new THREE.PerspectiveCamera(
      45,
      this.canvas.clientWidth / this.canvas.clientHeight,
      0.1,
      1000
    );
    this.camera.position.set(0, 8, 25);
    this.camera.lookAt(0, 2, 0);

    // Default camera state (for resetting after fly-in)
    this.defaultCameraPos = { x: 0, y: 8, z: 25 };
    this.defaultLookAt = { x: 0, y: 2, z: 0 };

    // Renderer
    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      alpha: true,
    });
    this.renderer.setSize(this.canvas.clientWidth, this.canvas.clientHeight);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.2;

    // Clock for animation
    this.clock = new THREE.Clock();
  }

  /* ─── Material Palette ────────────────────────────────────── */
  getMaterials() {
    return {
      // Exterior — dark with gold wireframe edges
      exteriorWall: new THREE.MeshStandardMaterial({
        color: 0x1a1a2e,
        metalness: 0.3,
        roughness: 0.7,
        transparent: true,
        opacity: 0.9,
      }),
      roof: new THREE.MeshStandardMaterial({
        color: 0x252540,
        metalness: 0.5,
        roughness: 0.4,
      }),
      window: new THREE.MeshStandardMaterial({
        color: 0xd4a853,
        metalness: 0.8,
        roughness: 0.1,
        emissive: 0xd4a853,
        emissiveIntensity: 0.3,
        transparent: true,
        opacity: 0.6,
      }),
      // Structure — wireframe gold
      beam: new THREE.MeshStandardMaterial({
        color: 0xc9a227,
        wireframe: true,
        transparent: true,
        opacity: 0.6,
      }),
      // Rooms — translucent volumes
      roomVolume: new THREE.MeshStandardMaterial({
        color: 0x6b3a7d,
        transparent: true,
        opacity: 0.15,
        side: THREE.DoubleSide,
      }),
      roomEdge: new THREE.LineBasicMaterial({
        color: 0xd4a853,
        transparent: true,
        opacity: 0.4,
      }),
      // Interior — subtle accents
      furniture: new THREE.MeshStandardMaterial({
        color: 0xc9a227,
        metalness: 0.6,
        roughness: 0.3,
        transparent: true,
        opacity: 0.5,
      }),
    };
  }

  /* ─── Build Procedural Mansion ────────────────────────────── */
  buildMansion() {
    const mat = this.getMaterials();

    // ── Layer 0: Exterior Shell ──
    this.layers.exterior = new THREE.Group();
    this.layers.exterior.userData = { baseY: 0, explodeOffset: 6 };

    // Main body
    const mainBody = new THREE.Mesh(
      new THREE.BoxGeometry(14, 5, 8),
      mat.exteriorWall
    );
    mainBody.position.set(0, 2.5, 0);
    this.layers.exterior.add(mainBody);

    // Left wing
    const leftWing = new THREE.Mesh(
      new THREE.BoxGeometry(5, 4, 6),
      mat.exteriorWall
    );
    leftWing.position.set(-8, 2, 0);
    this.layers.exterior.add(leftWing);

    // Right wing
    const rightWing = new THREE.Mesh(
      new THREE.BoxGeometry(5, 4, 6),
      mat.exteriorWall
    );
    rightWing.position.set(8, 2, 0);
    this.layers.exterior.add(rightWing);

    // Roof
    const roofGeo = new THREE.ConeGeometry(10, 3, 4);
    const roof = new THREE.Mesh(roofGeo, mat.roof);
    roof.position.set(0, 6.5, 0);
    roof.rotation.y = Math.PI / 4;
    this.layers.exterior.add(roof);

    // Windows (gold-lit rectangles on facade)
    for (let i = -2; i <= 2; i++) {
      const win = new THREE.Mesh(
        new THREE.PlaneGeometry(1.2, 1.8),
        mat.window
      );
      win.position.set(i * 2.5, 3, 4.01);
      this.layers.exterior.add(win);
    }

    // Grand entrance
    const door = new THREE.Mesh(
      new THREE.PlaneGeometry(2.2, 3.5),
      mat.window
    );
    door.position.set(0, 1.75, 4.02);
    this.layers.exterior.add(door);

    // ── Layer 1: Structural Frame ──
    this.layers.structure = new THREE.Group();
    this.layers.structure.userData = { baseY: 0, explodeOffset: 2 };

    // Vertical columns
    const columnPositions = [
      [-6, 0, -3], [-6, 0, 3], [6, 0, -3], [6, 0, 3],
      [-3, 0, -3], [-3, 0, 3], [3, 0, -3], [3, 0, 3],
      [0, 0, -3], [0, 0, 3],
    ];
    columnPositions.forEach(pos => {
      const col = new THREE.Mesh(
        new THREE.CylinderGeometry(0.15, 0.15, 5, 8),
        mat.beam
      );
      col.position.set(pos[0], 2.5, pos[2]);
      this.layers.structure.add(col);
    });

    // Horizontal beams
    const beamPairs = [
      [[-6, 5, -3], [6, 5, -3]],
      [[-6, 5, 3], [6, 5, 3]],
      [[-6, 5, -3], [-6, 5, 3]],
      [[6, 5, -3], [6, 5, 3]],
      [[-6, 2.5, 0], [6, 2.5, 0]],
    ];
    beamPairs.forEach(([start, end]) => {
      const dir = new THREE.Vector3(
        end[0] - start[0], end[1] - start[1], end[2] - start[2]
      );
      const len = dir.length();
      const beam = new THREE.Mesh(
        new THREE.CylinderGeometry(0.08, 0.08, len, 6),
        mat.beam
      );
      beam.position.set(
        (start[0] + end[0]) / 2,
        (start[1] + end[1]) / 2,
        (start[2] + end[2]) / 2
      );
      beam.lookAt(new THREE.Vector3(end[0], end[1], end[2]));
      beam.rotateX(Math.PI / 2);
      this.layers.structure.add(beam);
    });

    // Foundation slab
    const foundation = new THREE.Mesh(
      new THREE.BoxGeometry(16, 0.3, 10),
      mat.beam
    );
    foundation.position.set(0, 0.15, 0);
    this.layers.structure.add(foundation);

    // ── Layer 2: Room Volumes ──
    this.layers.rooms = new THREE.Group();
    this.layers.rooms.userData = { baseY: 0, explodeOffset: -2 };

    const rooms = [
      { name: 'Grand Foyer', size: [4, 4, 4], pos: [0, 2, 1.5], color: 0x6b3a7d },
      { name: 'Master Suite', size: [5, 3.5, 3.5], pos: [-4, 2, -0.5], color: 0xd4763c },
      { name: 'Living Gallery', size: [5, 3.5, 3.5], pos: [4, 2, -0.5], color: 0xc2465a },
      { name: 'Kitchen', size: [3, 3, 3], pos: [-3, 1.5, 3], color: 0xc9a227 },
      { name: 'Spa Wing', size: [4, 3, 5], pos: [8, 1.5, 0], color: 0x6b3a7d },
      { name: 'Library', size: [4, 3, 5], pos: [-8, 1.5, 0], color: 0xd4a853 },
    ];

    rooms.forEach(room => {
      const roomGroup = new THREE.Group();

      // Translucent volume
      const volume = new THREE.Mesh(
        new THREE.BoxGeometry(...room.size),
        new THREE.MeshStandardMaterial({
          color: room.color,
          transparent: true,
          opacity: 0.12,
          side: THREE.DoubleSide,
        })
      );
      roomGroup.add(volume);

      // Wireframe edges
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(...room.size)),
        new THREE.LineBasicMaterial({ color: 0xd4a853, transparent: true, opacity: 0.5 })
      );
      roomGroup.add(edges);

      roomGroup.position.set(...room.pos);
      roomGroup.userData = {
        roomName: room.name,
        flyInPos: {
          x: room.pos[0],
          y: room.pos[1] + 0.5,
          z: room.pos[2] + room.size[2] * 0.8,
        },
        lookAt: { x: room.pos[0], y: room.pos[1], z: room.pos[2] },
      };

      this.layers.rooms.add(roomGroup);
      this.roomTargets.push(roomGroup);
    });

    // ── Layer 3: Interior Details ──
    this.layers.interior = new THREE.Group();
    this.layers.interior.userData = { baseY: 0, explodeOffset: -6 };

    // Abstract furniture silhouettes
    const furnitureItems = [
      { geo: [3, 0.4, 1.5], pos: [0, 0.5, 1.5] },       // Foyer table
      { geo: [2, 1, 0.8], pos: [-4, 0.8, -0.5] },         // Master bed
      { geo: [3.5, 0.3, 2], pos: [4, 0.4, -0.5] },        // Sofa
      { geo: [1.5, 1, 1.5], pos: [-3, 0.8, 3] },           // Kitchen island
      { geo: [0.6, 2, 0.6], pos: [-8.5, 1, -1.5] },        // Bookshelf
      { geo: [0.6, 2, 0.6], pos: [-7.5, 1, -1.5] },        // Bookshelf 2
      { geo: [2, 0.5, 2], pos: [8, 0.5, 0] },              // Spa tub
    ];

    furnitureItems.forEach(item => {
      const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(...item.geo),
        mat.furniture
      );
      mesh.position.set(...item.pos);
      this.layers.interior.add(mesh);
    });

    // Add all layers to scene
    Object.values(this.layers).forEach(layer => this.scene.add(layer));

    // Ground plane (subtle reflection)
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(60, 60),
      new THREE.MeshStandardMaterial({
        color: 0x0a0a0f,
        metalness: 0.8,
        roughness: 0.2,
      })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.01;
    this.scene.add(ground);
  }

  /* ─── Lighting ────────────────────────────────────────────── */
  addLighting() {
    // Ambient
    const ambient = new THREE.AmbientLight(0x1a1a2e, 0.4);
    this.scene.add(ambient);

    // Main sunset-colored directional
    const sunLight = new THREE.DirectionalLight(0xd4763c, 1.2);
    sunLight.position.set(-10, 15, 10);
    this.scene.add(sunLight);

    // Gold accent rim
    const goldRim = new THREE.PointLight(0xc9a227, 0.8, 50);
    goldRim.position.set(10, 8, -5);
    this.scene.add(goldRim);

    // Violet fill
    const violetFill = new THREE.PointLight(0x6b3a7d, 0.5, 40);
    violetFill.position.set(-8, 5, 8);
    this.scene.add(violetFill);

    // Under-glow
    const underGlow = new THREE.PointLight(0xd4a853, 0.3, 20);
    underGlow.position.set(0, -2, 5);
    this.scene.add(underGlow);
  }

  /* ─── Deconstruction Logic ────────────────────────────────── */
  setDeconstructionProgress(progress) {
    this.deconstructionProgress = Math.max(0, Math.min(1, progress));
    const t = this.deconstructionProgress;

    // Easing: cubic ease-out
    const ease = (x) => 1 - Math.pow(1 - x, 3);
    const eased = ease(t);

    // Separate each layer along Y axis
    Object.entries(this.layers).forEach(([key, group]) => {
      const offset = group.userData.explodeOffset || 0;
      group.position.y = eased * offset;

      // Fade opacity changes for outer layers at high deconstruction
      if (key === 'exterior') {
        group.children.forEach(child => {
          if (child.material && child.material.opacity !== undefined) {
            child.material.opacity = Math.max(0.1, 0.9 - eased * 0.7);
          }
        });
      }
    });

    // Camera pulls back as deconstruction increases
    const camZ = 25 + eased * 10;
    const camY = 8 + eased * 6;
    if (!this.flyInTarget) {
      this.camera.position.z += (camZ - this.camera.position.z) * 0.05;
      this.camera.position.y += (camY - this.camera.position.y) * 0.05;
    }

    // Update active layer indicator
    if (t < 0.25) this.activeLayer = 'exterior';
    else if (t < 0.5) this.activeLayer = 'structure';
    else if (t < 0.75) this.activeLayer = 'rooms';
    else this.activeLayer = 'interior';

    this.updateLayerIndicator();
  }

  /* ─── Fly-In to Room ──────────────────────────────────────── */
  flyToRoom(roomGroup) {
    if (this.isAnimating) return;
    this.isAnimating = true;
    this.flyInTarget = roomGroup;

    const target = roomGroup.userData;
    const startPos = this.camera.position.clone();
    const endPos = new THREE.Vector3(target.flyInPos.x, target.flyInPos.y, target.flyInPos.z);
    const lookAt = new THREE.Vector3(target.lookAt.x, target.lookAt.y, target.lookAt.z);

    let progress = 0;
    const duration = 2000;
    const startTime = performance.now();

    const animateFlyIn = (now) => {
      progress = Math.min(1, (now - startTime) / duration);
      // Smooth step easing
      const t = progress * progress * (3 - 2 * progress);

      this.camera.position.lerpVectors(startPos, endPos, t);
      this.camera.lookAt(lookAt);

      if (progress < 1) {
        requestAnimationFrame(animateFlyIn);
      } else {
        this.isAnimating = false;
        this.showRoomLabel(roomGroup);
      }
    };

    requestAnimationFrame(animateFlyIn);
  }

  /* ─── Reset Camera ────────────────────────────────────────── */
  resetCamera() {
    if (this.isAnimating) return;
    this.isAnimating = true;
    this.flyInTarget = null;

    const startPos = this.camera.position.clone();
    const endPos = new THREE.Vector3(
      this.defaultCameraPos.x,
      this.defaultCameraPos.y,
      this.defaultCameraPos.z
    );
    const lookAt = new THREE.Vector3(
      this.defaultLookAt.x,
      this.defaultLookAt.y,
      this.defaultLookAt.z
    );
    const startTime = performance.now();
    const duration = 1500;

    const animateReset = (now) => {
      const progress = Math.min(1, (now - startTime) / duration);
      const t = progress * progress * (3 - 2 * progress);

      this.camera.position.lerpVectors(startPos, endPos, t);
      this.camera.lookAt(lookAt);

      if (progress < 1) {
        requestAnimationFrame(animateReset);
      } else {
        this.isAnimating = false;
      }
    };

    requestAnimationFrame(animateReset);
    this.hideRoomLabels();
  }

  /* ─── Room Labels ─────────────────────────────────────────── */
  showRoomLabel(roomGroup) {
    const existing = document.querySelector('.room-label');
    if (existing) existing.remove();

    const label = document.createElement('div');
    label.className = 'room-label';
    label.textContent = roomGroup.userData.roomName;
    document.body.appendChild(label);

    // Project 3D position to screen
    const vector = new THREE.Vector3();
    roomGroup.getWorldPosition(vector);
    vector.project(this.camera);

    const x = (vector.x * 0.5 + 0.5) * this.canvas.clientWidth;
    const y = (-vector.y * 0.5 + 0.5) * this.canvas.clientHeight;

    label.style.left = x + 'px';
    label.style.top = (y - 60) + 'px';

    requestAnimationFrame(() => label.classList.add('visible'));
  }

  hideRoomLabels() {
    document.querySelectorAll('.room-label').forEach(el => {
      el.classList.remove('visible');
      setTimeout(() => el.remove(), 400);
    });
  }

  /* ─── Layer Progress Indicator ────────────────────────────── */
  updateLayerIndicator() {
    const buttons = document.querySelectorAll('.layer-btn');
    const layerOrder = ['exterior', 'structure', 'rooms', 'interior'];
    const activeIndex = layerOrder.indexOf(this.activeLayer);

    buttons.forEach((btn, i) => {
      if (i <= activeIndex) {
        btn.classList.add('bg-gold-400');
        btn.classList.remove('bg-white/20');
      } else {
        btn.classList.remove('bg-gold-400');
        btn.classList.add('bg-white/20');
      }
    });
  }

  /* ─── Animation Loop ──────────────────────────────────────── */
  animate() {
    requestAnimationFrame(() => this.animate());

    const elapsed = this.clock.getElapsedTime();

    // Gentle camera sway from mouse
    if (!this.flyInTarget && !this.isAnimating) {
      this.camera.position.x += (this.mouseX * 3 - this.camera.position.x) * 0.02;
      const targetLookY = 2 + this.mouseY * 1;
      this.camera.lookAt(0, targetLookY, 0);
    }

    // Subtle layer breathing
    Object.values(this.layers).forEach((layer, i) => {
      layer.rotation.y = Math.sin(elapsed * 0.15 + i) * 0.005;
    });

    this.renderer.render(this.scene, this.camera);
  }

  /* ─── Event Bindings ──────────────────────────────────────── */
  bindEvents() {
    // Resize
    window.addEventListener('resize', () => {
      const w = this.canvas.clientWidth;
      const h = this.canvas.clientHeight;
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(w, h);
    });

    // Mouse parallax
    window.addEventListener('mousemove', (e) => {
      this.mouseX = (e.clientX / window.innerWidth - 0.5) * 2;
      this.mouseY = (e.clientY / window.innerHeight - 0.5) * 2;
    });

    // Scroll-driven deconstruction
    window.addEventListener('scroll', () => {
      const heroSection = document.getElementById('hero');
      if (!heroSection) return;

      const rect = heroSection.getBoundingClientRect();
      const scrolled = -rect.top;
      const maxScroll = heroSection.offsetHeight;
      const progress = Math.max(0, Math.min(1, scrolled / maxScroll));

      this.setDeconstructionProgress(progress);

      // Show/hide progress indicator
      const indicator = document.getElementById('deconstruct-progress');
      if (indicator) {
        indicator.style.opacity = progress > 0.05 ? '1' : '0';
      }
    });

    // Click on room to fly in (raycasting)
    this.canvas.addEventListener('click', (e) => {
      if (this.deconstructionProgress < 0.5) return;

      const rect = this.canvas.getBoundingClientRect();
      const mouse = new THREE.Vector2(
        ((e.clientX - rect.left) / rect.width) * 2 - 1,
        -((e.clientY - rect.top) / rect.height) * 2 + 1
      );

      const raycaster = new THREE.Raycaster();
      raycaster.setFromCamera(mouse, this.camera);

      for (const room of this.roomTargets) {
        const intersects = raycaster.intersectObjects(room.children, true);
        if (intersects.length > 0) {
          this.flyToRoom(room);
          return;
        }
      }

      // Click outside rooms — reset
      if (this.flyInTarget) {
        this.resetCamera();
      }
    });

    // Layer indicator buttons
    document.querySelectorAll('.layer-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const layer = btn.dataset.layer;
        const layerOrder = ['exterior', 'structure', 'rooms', 'interior'];
        const index = layerOrder.indexOf(layer);
        const targetProgress = index / (layerOrder.length - 1);

        // Animate scroll to match
        const heroSection = document.getElementById('hero');
        const targetScroll = targetProgress * heroSection.offsetHeight;
        window.scrollTo({ top: targetScroll, behavior: 'smooth' });
      });
    });

    // Deconstruct button
    const deconstructBtn = document.getElementById('deconstruct-btn');
    if (deconstructBtn) {
      deconstructBtn.addEventListener('click', () => {
        const heroSection = document.getElementById('hero');
        window.scrollTo({
          top: heroSection.offsetHeight * 0.6,
          behavior: 'smooth',
        });
      });
    }
  }
}
