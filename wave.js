// Project a fine, undulating ribbon of dots onto the gallery masthead.
function drawWave(canvas) {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let width, height, last, frame;
  const start = performance.now();
  function paint(now) {
    if (!canvas.isConnected) return;
    const progress = still ? 1 : Math.min(1, (now - start) / 4700);
    if (progress < 1) frame = requestAnimationFrame(paint);
    if (now - last < 36 && progress < 1) return;
    last = now;
    const drift = (1 - progress) ** 2;
    const columns = Math.ceil(width / 6.3),
      rows = 31;
    ctx.clearRect(0, 0, width, height);
    for (let i = 0; i <= columns; i++) {
      const u = i / columns;
      const phase = u * 10.5 + drift * 1.9;
      for (let j = 0; j <= rows; j++) {
        const v = j / rows;
        const x = u * width + v * width * 0.053;
        const y =
          height *
          (0.49 +
            0.83 *
              (0.192 * Math.sin(phase + v * 2.5 - 1.15) +
                0.102 * Math.cos(phase * 1.87 + v * 2.4) +
                0.5 * (v - 0.5) +
                0.104 * Math.sin(v * 4.2 - phase * 0.58)));
        const l = Math.sin(v * 3.14);
        const lime = Math.cos(phase - 3.4 + v * 2.5) > 0.68;
        ctx.fillStyle = lime ? '#c5fc54' : '#9ab3c3';
        ctx.globalAlpha = (0.22 + 0.27 * l) * (0.75 + 0.25 * Math.sin(phase * 1.5 + v * 4));
        ctx.beginPath();
        ctx.arc(x, y, 0.67 + 0.33 * l, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }
  function size() {
    const scale = Math.min(2, window.devicePixelRatio || 1);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = width * scale;
    canvas.height = height * scale;
    ctx.scale(scale, scale);
    last = -100;
    cancelAnimationFrame(frame);
    paint(performance.now());
  }
  const observer = new ResizeObserver(() => {
    if (canvas.isConnected) size();
    else observer.disconnect();
  });
  observer.observe(canvas);
}
