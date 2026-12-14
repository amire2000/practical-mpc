function initBallPlayground(playground) {
  const form = playground.querySelector("form");
  const canvas = playground.querySelector("canvas");
  const context = canvas.getContext("2d");
  if (!context) return;

  const horizonOutput = playground.querySelector("[data-horizon]");
  const playbackOutput = playground.querySelector("[data-playback]");
  const trials = [
    { name: "brake", acceleration: -2, color: "#963f20", dash: [], key: "solid" },
    { name: "coast", acceleration: 0, color: "#2459a6", dash: [7, 4], key: "dashed" },
    { name: "accelerate", acceleration: 2, color: "#14665c", dash: [2, 4], key: "dotted" },
  ];
  const number = new Intl.NumberFormat("en", { maximumFractionDigits: 2, useGrouping: false });
  const format = (value) => number.format(Math.abs(value) < 0.005 ? 0 : value);
  let prediction;
  let elapsed = 0;
  let frame;

  for (const trial of trials) {
    const row = playground.querySelector(`[data-trial="${trial.name}"]`);
    row.style.setProperty("--ball-color", trial.color);
    row.style.setProperty("--ball-line", trial.key);
    trial.cells = row.querySelectorAll("td");
  }

  function advance({ position, velocity }, acceleration, dt) {
    // Use the starting velocity for this step, as in Module 01.
    return {
      position: position + velocity * dt + 0.5 * acceleration * dt ** 2,
      velocity: velocity + acceleration * dt,
    };
  }

  function draw() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!prediction || width < 100 || height === 0) return;

    const scale = window.devicePixelRatio || 1;
    const pixelWidth = Math.round(width * scale);
    const pixelHeight = Math.round(height * scale);
    if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
      canvas.width = pixelWidth;
      canvas.height = pixelHeight;
    }
    context.setTransform(pixelWidth / width, 0, 0, pixelHeight / height, 0, 0);
    context.clearRect(0, 0, width, height);
    context.font = "12px system-ui, sans-serif";
    context.lineCap = "round";

    const { dt, steps, target, horizon, low, high } = prediction;
    const left = 54;
    const right = width - 20;
    const top = 30;
    const bottom = height - 49;
    const x = (time) => left + (time / horizon) * (right - left);
    const y = (position) => bottom - ((position - low) / (high - low)) * (bottom - top);

    context.setLineDash([]);
    context.lineWidth = 1;
    context.fillStyle = "#34435b";
    context.strokeStyle = "#cdd5e2";
    for (let tick = 0; tick <= 4; tick += 1) {
      const position = low + (tick / 4) * (high - low);
      const row = y(position);
      context.beginPath();
      context.moveTo(left, row);
      context.lineTo(right, row);
      context.stroke();
      context.textAlign = "right";
      context.fillText(format(position), left - 6, row + 4);
      context.textAlign = "center";
      context.fillText(format(horizon * tick / 4), x(horizon * tick / 4), bottom + 19);
    }
    context.textAlign = "left";
    context.fillText("Position (m)", left, 18);
    context.textAlign = "center";
    context.fillText("Time (s)", (left + right) / 2, height - 9);

    const targetRow = y(target);
    context.strokeStyle = "#a62245";
    context.fillStyle = "#a62245";
    context.setLineDash([6, 3]);
    context.beginPath();
    context.moveTo(left, targetRow);
    context.lineTo(right, targetRow);
    context.stroke();
    context.textAlign = "right";
    context.fillText(`Target ${format(target)} m`, right, 18);

    const step = Math.min(Math.floor(elapsed / dt), steps);
    for (const trial of trials) {
      context.strokeStyle = trial.color;
      context.fillStyle = trial.color;
      context.lineWidth = 2;
      context.setLineDash(trial.dash);
      context.beginPath();
      context.moveTo(left, y(trial.samples[0].position));
      for (let index = 1; index <= steps; index += 1) {
        context.lineTo(x(index * dt), y(trial.samples[index].position));
      }
      context.stroke();

      context.beginPath();
      trial.samples.forEach(({ position }, index) => {
        const sampleX = x(index * dt);
        const sampleY = y(position);
        context.moveTo(sampleX + 1.65, sampleY);
        context.arc(sampleX, sampleY, 1.65, 0, Math.PI * 2);
      });
      context.fill();

      const state = advance(trial.samples[step], trial.acceleration, elapsed - step * dt);
      context.beginPath();
      context.arc(x(elapsed), y(state.position), 4, 0, Math.PI * 2);
      context.fill();
    }
    playbackOutput.value = `Playback ${format(elapsed)} s`;
  }

  function update() {
    if (!form.checkValidity()) return false;
    cancelAnimationFrame(frame);
    elapsed = 0;
    const steps = form.elements.steps.valueAsNumber;
    const dt = form.elements.dt.valueAsNumber;
    const target = form.elements.target.valueAsNumber;
    const positions = [target, 0];
    for (const trial of trials) {
      trial.samples = [{ position: 0, velocity: 2 }];
      for (let index = 0; index < steps; index += 1) {
        trial.samples.push(advance(trial.samples[index], trial.acceleration, dt));
      }
      positions.push(...trial.samples.map((state) => state.position));
      const endpoint = trial.samples[steps];
      trial.cells[0].textContent = format(endpoint.position);
      trial.cells[1].textContent = format(endpoint.velocity);
    }
    const low = Math.min(...positions);
    const high = Math.max(...positions);
    const padding = Math.max((high - low) * 0.08, 0.5);
    prediction = { steps, dt, target, horizon: steps * dt, low: low - padding, high: high + padding };
    horizonOutput.value = `Prediction horizon ${format(prediction.horizon)} s`;
    draw();
    return true;
  }

  form.querySelector("button").disabled = false;
  form.addEventListener("input", update);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!update()) return;
    const horizon = prediction.horizon;
    const duration = Math.min(6000, Math.max(500, horizon * 1000));
    const start = performance.now();
    function play(now) {
      elapsed = horizon * Math.min(1, (now - start) / duration);
      draw();
      if (elapsed < horizon) frame = requestAnimationFrame(play);
    }
    frame = requestAnimationFrame(play);
  });

  update();
  new ResizeObserver(draw).observe(canvas);
}

const ballPlayground = document.querySelector("#ball-playground-demo");
if (ballPlayground) initBallPlayground(ballPlayground);
