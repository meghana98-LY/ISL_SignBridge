// Share one WebGL context between playback and all card snapshots.
class SignPlayer {
  constructor(container, cards, subtitle) {
    this.cards = document.getElementById(cards);
    this.subtitle = document.getElementById(subtitle);
    this.duration = 2200;
    this.avatar = new Avatar3D(container);
  }
  load(items) {
    this.avatar.stop();
    this.avatar.resize();
    this.cards.replaceChildren();
    this.tokens = items.map(item => item.token);
    const previews = new Map();
    items.forEach(({token, label, has_video, video_url}, index) => {
      const col = document.createElement('div');
      col.className = 'col-sm-6';
      const card = document.createElement('button');
      card.className = 'sign-card text-center w-100 p-2 text-white';
      card.disabled = !Avatar3D.has(token);
      if (!card.disabled) {
        const canvas = document.createElement('canvas');
        canvas.className = 'mini-avatar-box mb-2';
        if (!previews.has(token)) {
          this.avatar.preview(token,canvas);
          previews.set(token,canvas);
        } else {
          canvas.width = canvas.height = 280;
          canvas.getContext('2d').drawImage(previews.get(token),0,0);
        }
        card.append(canvas);
        card.onclick = () => this.play(index);
      }
      const action = document.createElement('div');
      action.className = card.disabled ? 'small text-warning' : 'small text-info';
      action.textContent = card.disabled ? 'No motion available' : 'Replay sign';
      card.append(label || token,action);
      col.append(card);
      if (has_video && video_url) {
        const video = document.createElement('video');
        video.controls = true;
        video.src = video_url;
        video.className = 'w-100 rounded';
        col.append(video);
      }
      this.cards.append(col);
    });
    this.play();
  }
  play(single) {
    if (!this.tokens?.length) return;
    this.avatar.container.scrollIntoView({block:'center'});
    const tokens = single == null ? this.tokens : [this.tokens[single]];
    const buttons = [...this.cards.querySelectorAll('button')];
    const missing = tokens.filter(t => !Avatar3D.has(t));
    if (missing.length) {
      this.avatar.stop();
      this.subtitle.textContent = 'Incomplete sequence';
      buttons.forEach(b => b.style.borderColor = '');
      return;
    }
    this.avatar.playSequence(tokens,this.duration,(word,i) => {
      if (!word) {
        const clip = SIGN_MOTION[tokens.at(-1)];
        const still = clip.frames[clip.preview];
        this.avatar.pose(still,still,0);
      }
      this.subtitle.textContent = word ?
        `${i+1} / ${tokens.length} · ${word.replaceAll('_',' ')}` :
        `Still · ${tokens.at(-1).replaceAll('_',' ')}`;
      buttons.forEach((b,j) => b.style.borderColor = word && j === (single ?? i) ? '#00e5ff' : '');
    });
  }
}
