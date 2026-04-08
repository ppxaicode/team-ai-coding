const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const scoreEl = document.getElementById('score');
const bestScoreEl = document.getElementById('bestScore');
const statusText = document.getElementById('statusText');
const overlay = document.getElementById('overlay');
const overlayBadge = document.getElementById('overlayBadge');
const overlayTitle = document.getElementById('overlayTitle');
const overlayText = document.getElementById('overlayText');
const primaryAction = document.getElementById('primaryAction');
const secondaryAction = document.getElementById('secondaryAction');
const pauseButton = document.getElementById('pauseButton');
const themeButton = document.getElementById('themeButton');
const speedButtons = [...document.querySelectorAll('.speed-button')];
const controlButtons = [...document.querySelectorAll('.control-button')];

const gridSize = 14;
const tileSize = canvas.width / gridSize;
const bestScoreKey = 'snake-best-score';

const speedMap = {
  normal: 150,
  fast: 95,
};

let snake;
let food;
let direction;
let queuedDirection;
let score;
let bestScore = Number(localStorage.getItem(bestScoreKey) || 0);
let gameInterval = null;
let started = false;
let paused = true;
let glowMode = false;
let speed = 'normal';

bestScoreEl.textContent = String(bestScore);

function randomCell() {
  return {
    x: Math.floor(Math.random() * gridSize),
    y: Math.floor(Math.random() * gridSize),
  };
}

function placeFood() {
  let nextFood = randomCell();
  while (snake.some((segment) => segment.x === nextFood.x && segment.y === nextFood.y)) {
    nextFood = randomCell();
  }
  food = nextFood;
}

function resetState() {
  snake = [
    { x: 7, y: 7 },
    { x: 6, y: 7 },
    { x: 5, y: 7 },
  ];
  direction = 'right';
  queuedDirection = 'right';
  score = 0;
  scoreEl.textContent = '0';
  placeFood();
  draw();
}

function setStatus(text) {
  statusText.textContent = `Status: ${text}`;
}

function updateOverlay({ visible, badge, title, text, primaryLabel, secondaryLabel = 'Pause', secondaryDisabled = false }) {
  overlay.classList.toggle('is-visible', visible);
  overlayBadge.textContent = badge;
  overlayTitle.textContent = title;
  overlayText.textContent = text;
  primaryAction.textContent = primaryLabel;
  secondaryAction.textContent = secondaryLabel;
  secondaryAction.disabled = secondaryDisabled;
  secondaryAction.style.opacity = secondaryDisabled ? '0.5' : '1';
}

function setSpeed(nextSpeed) {
  speed = nextSpeed;
  speedButtons.forEach((button) => button.classList.toggle('is-active', button.dataset.speed === nextSpeed));
  if (started && !paused) {
    startLoop();
  }
}

function startLoop() {
  clearInterval(gameInterval);
  gameInterval = setInterval(tick, speedMap[speed]);
}

function startGame() {
  if (!started) {
    resetState();
    started = true;
  }
  paused = false;
  startLoop();
  setStatus('running');
  updateOverlay({
    visible: false,
    badge: 'Go!',
    title: 'Snake Game',
    text: 'Stay alive and chase a new high score.',
    primaryLabel: 'Resume',
  });
  pauseButton.textContent = 'Pause';
}

function pauseGame(showOverlay = true) {
  if (!started) return;
  paused = true;
  clearInterval(gameInterval);
  setStatus('paused');
  pauseButton.textContent = 'Resume';
  if (showOverlay) {
    updateOverlay({
      visible: true,
      badge: 'Paused',
      title: 'Game paused',
      text: 'Take a breath. Tap resume when you are ready.',
      primaryLabel: 'Resume',
      secondaryLabel: 'Restart',
    });
  }
}

function restartGame() {
  clearInterval(gameInterval);
  started = true;
  paused = false;
  resetState();
  startLoop();
  setStatus('running');
  pauseButton.textContent = 'Pause';
  updateOverlay({
    visible: false,
    badge: 'Fresh run',
    title: 'Snake Game',
    text: 'Stay alive and chase a new high score.',
    primaryLabel: 'Resume',
  });
}

function endGame() {
  clearInterval(gameInterval);
  paused = true;
  if (score > bestScore) {
    bestScore = score;
    localStorage.setItem(bestScoreKey, String(bestScore));
    bestScoreEl.textContent = String(bestScore);
  }
  setStatus(`game over — final score ${score}`);
  pauseButton.textContent = 'Restart';
  updateOverlay({
    visible: true,
    badge: score === bestScore && score > 0 ? 'New best!' : 'Game over',
    title: score === bestScore && score > 0 ? `New high score: ${score}` : `Final score: ${score}`,
    text: 'You clipped a wall or your own tail. Want another round?',
    primaryLabel: 'Play again',
    secondaryLabel: 'Pause',
    secondaryDisabled: true,
  });
}

function canTurn(next) {
  return !(
    (direction === 'up' && next === 'down') ||
    (direction === 'down' && next === 'up') ||
    (direction === 'left' && next === 'right') ||
    (direction === 'right' && next === 'left')
  );
}

function queueDirection(next) {
  if (canTurn(next)) {
    queuedDirection = next;
    if (!started) {
      startGame();
    }
  }
}

function tick() {
  direction = queuedDirection;
  const head = { ...snake[0] };

  if (direction === 'up') head.y -= 1;
  if (direction === 'down') head.y += 1;
  if (direction === 'left') head.x -= 1;
  if (direction === 'right') head.x += 1;

  const hitWall = head.x < 0 || head.x >= gridSize || head.y < 0 || head.y >= gridSize;
  const hitSelf = snake.some((segment) => segment.x === head.x && segment.y === head.y);

  if (hitWall || hitSelf) {
    endGame();
    return;
  }

  snake.unshift(head);

  if (head.x === food.x && head.y === food.y) {
    score += 10;
    scoreEl.textContent = String(score);
    setStatus('running — snack collected');
    placeFood();
    if (score > bestScore) {
      bestScoreEl.textContent = String(score);
    }
  } else {
    snake.pop();
  }

  draw();
}

function roundedRect(x, y, width, height, radius, fill) {
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.arcTo(x + width, y, x + width, y + height, radius);
  ctx.arcTo(x + width, y + height, x, y + height, radius);
  ctx.arcTo(x, y + height, x, y, radius);
  ctx.arcTo(x, y, x + width, y, radius);
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
}

function drawBoard() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  for (let x = 0; x < gridSize; x += 1) {
    for (let y = 0; y < gridSize; y += 1) {
      ctx.fillStyle = (x + y) % 2 === 0 ? 'rgba(255,255,255,0.025)' : 'rgba(255,255,255,0.045)';
      ctx.fillRect(x * tileSize, y * tileSize, tileSize, tileSize);
    }
  }
}

function drawFood() {
  const x = food.x * tileSize + tileSize * 0.16;
  const y = food.y * tileSize + tileSize * 0.16;
  const size = tileSize * 0.68;
  roundedRect(x, y, size, size, 10, glowMode ? '#ff84cf' : '#ff7a90');
  ctx.fillStyle = '#fff5f7';
  ctx.beginPath();
  ctx.arc(food.x * tileSize + tileSize / 2, food.y * tileSize + tileSize / 2, tileSize * 0.12, 0, Math.PI * 2);
  ctx.fill();
}

function drawSnake() {
  snake.forEach((segment, index) => {
    const padding = index === 0 ? tileSize * 0.1 : tileSize * 0.13;
    const x = segment.x * tileSize + padding;
    const y = segment.y * tileSize + padding;
    const size = tileSize - padding * 2;
    const fill = index === 0
      ? (glowMode ? '#7cc7ff' : '#67f7c1')
      : (glowMode ? 'rgba(124,199,255,0.82)' : 'rgba(103,247,193,0.82)');
    roundedRect(x, y, size, size, 8, fill);

    if (index === 0) {
      ctx.fillStyle = '#082031';
      const eyeRadius = tileSize * 0.06;
      const eyeOffsetX = direction === 'left' ? tileSize * 0.24 : tileSize * 0.5;
      const secondEyeOffsetX = direction === 'left' ? tileSize * 0.24 : tileSize * 0.58;
      const eyeYTop = direction === 'up' ? tileSize * 0.24 : tileSize * 0.38;
      const eyeYBottom = direction === 'up' ? tileSize * 0.24 : tileSize * 0.58;
      const originX = segment.x * tileSize;
      const originY = segment.y * tileSize;
      [[eyeOffsetX, eyeYTop], [secondEyeOffsetX, eyeYBottom]].forEach(([ex, ey]) => {
        ctx.beginPath();
        ctx.arc(originX + ex, originY + ey, eyeRadius, 0, Math.PI * 2);
        ctx.fill();
      });
    }
  });
}

function draw() {
  drawBoard();
  drawFood();
  drawSnake();
}

document.addEventListener('keydown', (event) => {
  const key = event.key.toLowerCase();
  const mapping = {
    arrowup: 'up',
    w: 'up',
    arrowdown: 'down',
    s: 'down',
    arrowleft: 'left',
    a: 'left',
    arrowright: 'right',
    d: 'right',
  };

  if (key === ' ' || key === 'escape') {
    event.preventDefault();
    if (!started) {
      startGame();
    } else if (paused) {
      startGame();
    } else {
      pauseGame(true);
    }
    return;
  }

  const next = mapping[key];
  if (next) {
    event.preventDefault();
    queueDirection(next);
  }
});

controlButtons.forEach((button) => {
  const handler = () => queueDirection(button.dataset.direction);
  button.addEventListener('click', handler);
  button.addEventListener('touchstart', (event) => {
    event.preventDefault();
    handler();
  }, { passive: false });
});

primaryAction.addEventListener('click', () => {
  if (!started || pauseButton.textContent === 'Restart' || overlayTitle.textContent.startsWith('Final') || overlayTitle.textContent.startsWith('New high')) {
    restartGame();
  } else {
    startGame();
  }
});

secondaryAction.addEventListener('click', () => {
  if (secondaryAction.disabled) return;
  restartGame();
});

pauseButton.addEventListener('click', () => {
  if (!started) {
    startGame();
  } else if (paused) {
    if (pauseButton.textContent === 'Restart') {
      restartGame();
    } else {
      startGame();
    }
  } else {
    pauseGame(true);
  }
});

themeButton.addEventListener('click', () => {
  glowMode = !glowMode;
  document.body.classList.toggle('glow-mode', glowMode);
  themeButton.textContent = glowMode ? 'Classic' : 'Glow';
  draw();
});

speedButtons.forEach((button) => {
  button.addEventListener('click', () => setSpeed(button.dataset.speed));
});

resetState();
updateOverlay({
  visible: true,
  badge: 'Ready?',
  title: 'Tap start to play',
  text: 'Use arrow keys, WASD, or the touch controls below.',
  primaryLabel: 'Start game',
  secondaryLabel: 'Pause',
  secondaryDisabled: true,
});
setStatus('waiting to start');
