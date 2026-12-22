// Camera faces the signer. Source right hand is on the viewer's left.
class Avatar3D {
  static has(token) {
    return Object.prototype.hasOwnProperty.call(SIGN_MOTION, token);
  }

  constructor(id) {
    this.container = document.getElementById(id);
    this.scene = new THREE.Scene();
    this.camera = new THREE.OrthographicCamera(-2, 2, 1.35, -1.35, .01, 30);
    this.renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.container.replaceChildren(this.renderer.domElement);
    if (THREE.OrbitControls) {
      this.controls = new THREE.OrbitControls(this.camera, this.renderer.domElement);
      this.controls.enablePan = false;
      this.controls.minZoom = .75;
      this.controls.maxZoom = 2.5;
      this.controls.minAzimuthAngle = -.95;
      this.controls.maxAzimuthAngle = .95;
      this.controls.minPolarAngle = 1.25;
      this.controls.maxPolarAngle = 1.9;
      this.controls.addEventListener('change', () => this.render());
    }
    const light = new THREE.DirectionalLight(0xfff3e6, .88);
    light.position.set(-3, 5, 4);
    const rim = new THREE.DirectionalLight(0x92cbff, .75);
    rim.position.set(3, 2, -3);
    this.scene.add(light, rim, new THREE.HemisphereLight(0xfffafa, 0x99aacc, .85));
    this.sphere = new THREE.SphereGeometry(1, 24, 18);
    this.up = new THREE.Vector3(0, 1, 0);
    this.points = Array.from({length:47}, () => new THREE.Vector3());
    this.build();
    this.setTheme('human_male');
    this.resetCamera();
    this.resize();
    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(this.container);
    this.stop();
  }

  resize() {
    const w = this.container.clientWidth, h = this.container.clientHeight;
    if (!w || !h) return;
    const scale = Math.max(1.32, 1.52*h/w);
    Object.assign(this.camera, {top:scale, bottom:-scale, left:-scale*w/h, right:scale*w/h});
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
    this.render();
  }

  resetCamera() {
    this.camera.position.set(0, -.14, 6);
    this.camera.zoom = 1;
    this.camera.updateProjectionMatrix();
    if (this.controls) {
      this.controls.target.set(0, -.14, 0);
      this.controls.update();
    }
    this.render();
  }

  render() {
    this.renderer.render(this.scene, this.camera);
  }

  oval(parent, mat, x,y,z, w,h,d) {
    const mesh = new THREE.Mesh(this.sphere, mat);
    mesh.position.set(x,y,z);
    mesh.scale.set(w,h,d);
    parent.add(mesh);
    return mesh;
  }

  // Rounded tapered segments share their endpoints with adjacent joints.
  bone(mat, radius, endRadius) {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(endRadius, radius, 1, 12), mat);
    const joint = this.oval(this.scene, mat, 0,0,0, endRadius,endRadius,endRadius);
    const direction = new THREE.Vector3();
    this.scene.add(mesh);
    return (a,b) => {
      direction.subVectors(b,a);
      mesh.position.lerpVectors(a,b,.5);
      mesh.scale.y = Math.max(.0001, direction.length());
      mesh.quaternion.setFromUnitVectors(this.up, direction.normalize());
      joint.position.copy(b);
    };
  }

  build() {
    const material = color => new THREE.MeshStandardMaterial({color, roughness:.74});
    const skin = this.skin = material(0xdba07c);
    const shirt = this.shirt = material(0x255071);
    const hair = this.hair = material(0x281c22);
    const dark = material(0x221821), lip = material(0x934e45);
    const head = this.head = new THREE.Group();
    this.scene.add(head);
    const profile = [[.46,-2], [.48,-1.2], [.46,-.78], [.51,-.38],
      [.55,-.09], [.54,.033], [.48,.09], [.29,.135], [.15,.15], [0,.15]];
    const torso = new THREE.Mesh(new THREE.LatheGeometry(
      profile.map(pair => new THREE.Vector2(...pair)),48), shirt);
    torso.scale.z = .49;
    this.scene.add(torso);
    this.oval(this.scene, skin, 0,.19,0, .147,.239,.14);
    this.oval(this.scene, shirt, 0,.125,.015, .184,.048,.166);
    this.oval(head, skin, 0,0,0, .254,.325,.254);
    this.oval(head, hair, 0,.195,-.05, .276,.192,.252);
    this.oval(head, hair, -.072,.235,.12, .206,.098,.138).rotation.z = .28;
    this.longHair = this.oval(head, hair, 0,-.055,-.15, .318,.444,.165);
    this.oval(head, skin, 0,-.027,.245, .036,.052,.036);
    this.oval(head, lip, 0,-.132,.224, .062,.012,.01);
    const white = material(0xffffff);
    for (const s of [-1,1]) {
      this.oval(head, skin, .246*s,-.02,0,.043,.074,.036);
      this.oval(head, dark, .095*s,.034,.234,.019,.03,.013);
      this.oval(head, white, .095*s-.005,.044,.246,.005,.006,.004);
      this.oval(head, hair, .098*s,.099,.214,.056,.012,.014).rotation.z = -.085*s;
      this.oval(head, hair, .226*s,.118,-.008,.046,.127,.126);
    }
    this.arms = [1,-1].map(s => {
      const shoulder = new THREE.Vector3(.49*s,0,0);
      this.oval(this.scene, shirt, shoulder.x,0,0,.153,.151,.154);
      const sleeve = this.bone(shirt,.154,.105);
      const forearm = this.bone(skin,.095,.057);
      const hand = this.hand();
      return (elbow, wristIndex) => {
        sleeve(shoulder, elbow);
        forearm(elbow, this.points[wristIndex]);
        hand(wristIndex);
      };
    });
  }

  hand() {
    // Both faces of the palm follow the thumb base and metacarpals.
    const palm = new THREE.BufferGeometry();
    const vertices = new THREE.BufferAttribute(new Float32Array(6*3),3);
    palm.setAttribute('position',vertices);
    palm.setIndex([0,1,2, 0,2,3, 0,3,4, 0,4,5]);
    this.skin.side = THREE.DoubleSide;
    const web = new THREE.Mesh(palm,this.skin);
    web.frustumCulled = false;
    this.scene.add(web);
    const bones = [];
    const add = (i,j,r,t) => bones.push({i,j,move:this.bone(this.skin,r,t)});
    // Fan the palm out from the carpus to each knuckle.
    for (const i of [5,9,13,17]) add(0,i,.056,.035);
    add(0,1,.048,.038);
    add(1,5,.033,.031);
    for (const i of [5,9,13]) add(i,i+4,.034,.033);
    for (const i of [1,5,9,13,17]) {
      const r = i === 1 ? .033 : i === 17 ? .021 : .025;
      add(i,i+1,r*1.1,r);
      add(i+1,i+2,r,r*.87);
      add(i+2,i+3,r*.87,r*.74);
    }
    return offset => {
      [0,1,5,9,13,17].forEach((id,i) => {
        const v = this.points[offset+id];
        vertices.setXYZ(i,v.x,v.y,v.z);
      });
      vertices.needsUpdate = true;
      palm.computeVertexNormals();
      for (const b of bones) b.move(this.points[offset+b.i], this.points[offset+b.j]);
    };
  }

  setTheme(theme) {
    const colors = {
      human_male:[0xdba07c,0x244e72,0x251d22],
      human_female:[0xe6a77c,0x17646b,0x331e19],
      hologram:[0x68ebff,0x154569,0x13788d],
      studio:[0xdba080,0x424458,0x211a18]
    }[theme];
    [this.skin,this.shirt,this.hair].forEach((m,i) => m.color.setHex(colors[i]));
    this.longHair.visible = theme === 'human_female';
    this.render();
  }

  pose(a,b,t) {
    const p = this.points;
    for (let i=0; i<p.length; i++) {
      const value = k => (a[k] + (b[k]-a[k])*t) / 1000;
      p[i].set(value(i*3), value(i*3+1), value(i*3+2));
    }
    // Bound tracking outliers using shoulder width as the reference unit.
    // Translate the remaining chain together so later joint angles survive.
    const correction = new THREE.Vector3();
    for (const offset of [5,26]) {
      for (const finger of [1,5,9,13,17]) {
        const max = finger === 1 ? [.16,.11,.09,.08] : [.29,.115,.085,.067];
        for (let j=0; j<4; j++) {
          const k = offset+finger+j;
          correction.subVectors(p[k], p[j ? k-1 : offset]);
          const length = correction.length();
          if (length <= max[j]) continue;
          correction.multiplyScalar(max[j]/length-1);
          for (let m=k; m<=offset+finger+3; m++) p[m].add(correction);
        }
      }
    }
    this.head.position.set(p[0].x*.65, .53+(p[0].y-.53)*.48, .025);
    this.head.rotation.set(
      THREE.MathUtils.clamp((.55-p[0].y)*.8,-.24,.24),
      THREE.MathUtils.clamp((p[0].x-(p[1].x+p[2].x)/2)*3,-.38,.38),
      Math.atan2(p[1].y-p[2].y, p[1].x-p[2].x)
    );
    this.arms[0](p[3],5);
    this.arms[1](p[4],26);
    this.render();
  }

  preview(token, canvas) {
    const clip = SIGN_MOTION[token];
    const frame = clip.frames[clip.preview];
    this.pose(frame, frame, 0);
    const source = this.renderer.domElement;
    const size = Math.min(source.width, source.height);
    canvas.width = canvas.height = 280;
    canvas.getContext('2d').drawImage(source, (source.width-size)/2,
      (source.height-size)/2, size,size, 0,0,280,280);
  }

  stop() {
    cancelAnimationFrame(this.request);
    const rest = SIGN_MOTION.YES.frames[0];
    this.pose(rest,rest,0);
  }

  playSequence(tokens, duration, onChange) {
    this.stop();
    if (!tokens.length || !tokens.every(Avatar3D.has)) return;
    let index = 0, start;
    this.resize();
    onChange(tokens[index],index);
    const tick = now => {
      start ??= now;
      const phase = Math.min(1,(now-start)/duration);
      const frames = SIGN_MOTION[tokens[index]].frames;
      const time = phase*(frames.length-1);
      const i = Math.floor(time);
      if (index && phase < .08) {
        const last = SIGN_MOTION[tokens[index-1]].frames.at(-1);
        this.pose(last,frames[2],phase/.08);
      } else {
        this.pose(frames[i],frames[Math.min(i+1,frames.length-1)],time-i);
      }
      if (phase === 1) {
        if (++index === tokens.length) {
          onChange(null,-1);
          return;
        }
        start = now;
        onChange(tokens[index],index);
      }
      this.request = requestAnimationFrame(tick);
    };
    this.request = requestAnimationFrame(tick);
  }
}
