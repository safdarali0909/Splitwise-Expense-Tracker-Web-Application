/* ============================================
   SpendWise - Charts Only
   ============================================ */

// ---- Currency Formatter ----
function formatCurrency(amount) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(amount);
}

// ---- Chart color palette ----
const CHART_COLORS = [
  '#3b82f6', '#60a5fa', '#2563eb', '#1d4ed8',
  '#93c5fd', '#1e40af', '#2dd4bf', '#38bdf8',
  '#818cf8', '#a78bfa',
];

// ---- Simple Donut Chart ----
function drawDonut(canvasId, dataArr, legendId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const size = canvas.width;
  const cx = size / 2;
  const cy = size / 2;
  const r = size * 0.38;
  const lineW = size * 0.12;

  ctx.clearRect(0, 0, size, size);

  const total = dataArr.reduce((s, d) => s + d.value, 0);

  if (total === 0) {
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = '#ddd';
    ctx.lineWidth = lineW;
    ctx.stroke();

    ctx.fillStyle = '#666';
    ctx.font = '14px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('No data', cx, cy + 5);

    if (legendId) {
      const legend = document.getElementById(legendId);
      if (legend) legend.innerHTML = '';
    }
    return;
  }

  let start = -Math.PI / 2;

  dataArr.forEach((d, i) => {
    const slice = (d.value / total) * Math.PI * 2;

    ctx.beginPath();
    ctx.arc(cx, cy, r, start, start + slice);
    ctx.strokeStyle = d.color || CHART_COLORS[i % CHART_COLORS.length];
    ctx.lineWidth = lineW;
    ctx.stroke();

    start += slice;
  });

  // Center text
  ctx.fillStyle = '#000';
  ctx.font = 'bold 18px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(formatCurrency(total), cx, cy);

  // Legend
  if (legendId) {
    const legend = document.getElementById(legendId);
    if (legend) {
      legend.innerHTML = dataArr.map((d, i) =>
        `<div>
           <span style="display:inline-block;width:10px;height:10px;background:${d.color || CHART_COLORS[i]};margin-right:6px;"></span>
           ${d.label} (${((d.value/total)*100).toFixed(0)}%)
         </div>`
      ).join('');
    }
  }
}

// ---- Simple Bar Chart ----
function drawBarChart(canvasId, labels, values, color = '#3b82f6') {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;

  ctx.clearRect(0, 0, W, H);

  const max = Math.max(...values, 1);
  const padding = 40;
  const barGap = 10;
  const barWidth = 30;
  const chartHeight = H - 60;

  labels.forEach((label, i) => {
    const value = values[i];
    const barHeight = (value / max) * chartHeight;

    const x = padding + i * (barWidth + barGap);
    const y = H - barHeight - 30;

    ctx.fillStyle = color;
    ctx.fillRect(x, y, barWidth, barHeight);

    ctx.fillStyle = '#333';
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(label, x + barWidth / 2, H - 10);
  });
}

// ---- Date helpers ----
function getMonthName(m) {
  return ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m];
}

function todayStr() {
  const d = new Date();
  return d.toISOString().split('T')[0];
}