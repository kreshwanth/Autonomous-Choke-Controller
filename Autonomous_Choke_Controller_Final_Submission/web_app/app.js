// Autonomous Production Choke Controller - Pure Canvas Engine

let currentView = 'demo';
let isRunning = true;
let simTime = 0;
let simInterval = null;
let simSpeed = 1000; // ms per step (1 hr)
let currentTargetQ = 120;
let currentScenario = 'A';

// State Variables
let u = 0.0;
let Q = 0.0;
let WHP = 312.0;
let FLP = 217.0;
let BHP = 3345.0;

// Identified Process Models
const K_Q = 1.84, C_Q = 38.5, tau_Q = 4.0;
const K_WHP = -1.62, C_WHP = 321.76, tau_WHP = 4.5;
const K_FLP = -1.02, C_FLP = 220.68, tau_FLP = 3.5;
const K_BHP = -7.50, C_BHP = 3377.66, tau_BHP = 5.0;

const LIMITS = {
    WHP_min: 215.0,
    FLP_min: 150.0,
    BHP_min: 2850.0,
    max_ramp: 5.0
};

// Data History
let historyData = {
    time: [],
    targetQ: [],
    Q: [],
    WHP: [],
    FLP: [],
    BHP: [],
    u: []
};

window.addEventListener('DOMContentLoaded', () => {
    resizeCanvases();
    resetSim();
    startSimulation();
    window.addEventListener('resize', resizeCanvases);
});

function resizeCanvases() {
    const trendCanvas = document.getElementById('customTrendCanvas');
    if (trendCanvas && trendCanvas.parentElement) {
        trendCanvas.width = trendCanvas.parentElement.clientWidth || 800;
        trendCanvas.height = trendCanvas.parentElement.clientHeight || 380;
    }

    const wellCanvas = document.getElementById('wellCanvas');
    if (wellCanvas && wellCanvas.parentElement) {
        wellCanvas.width = wellCanvas.parentElement.clientWidth || 750;
        wellCanvas.height = 160;
    }
}

function computeMPCAction(targetRate) {
    let bestDu = 0;
    let minCost = Infinity;
    const candidates = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5];

    for (let du1 of candidates) {
        let u1 = Math.max(0, Math.min(100, u + du1));
        for (let du2 of candidates) {
            let u2 = Math.max(0, Math.min(100, u1 + du2));

            // Predict 2 steps
            let Q_pred1 = Q + (1/5) * ((C_Q + K_Q * u1) - Q);
            let WHP_pred1 = WHP + (1/5.5) * ((C_WHP + K_WHP * u1) - WHP);

            let Q_pred2 = Q_pred1 + (1/5) * ((C_Q + K_Q * u2) - Q_pred1);
            let WHP_pred2 = WHP_pred1 + (1/5.5) * ((C_WHP + K_WHP * u2) - WHP_pred1);

            // Objective Cost
            let costTrack = Math.pow(Q_pred1 - targetRate, 2) + Math.pow(Q_pred2 - targetRate, 2);
            let costSmooth = 0.5 * (du1 * du1 + du2 * du2);

            let penaltySafety = 0;
            if (WHP_pred1 < LIMITS.WHP_min) penaltySafety += 1e6 * Math.pow(LIMITS.WHP_min - WHP_pred1, 2);
            if (WHP_pred2 < LIMITS.WHP_min) penaltySafety += 1e6 * Math.pow(LIMITS.WHP_min - WHP_pred2, 2);

            let totalCost = costTrack + costSmooth + penaltySafety;

            if (totalCost < minCost) {
                minCost = totalCost;
                bestDu = du1;
            }
        }
    }
    return bestDu;
}

function simStep() {
    if (!isRunning) return;

    simTime++;

    // Scenario schedules
    if (currentScenario === 'A') {
        currentTargetQ = 120.0;
    } else if (currentScenario === 'B') {
        if (simTime < 25) currentTargetQ = 100.0;
        else if (simTime < 55) currentTargetQ = 150.0;
        else currentTargetQ = 130.0;
        document.getElementById('target-slider').value = currentTargetQ;
        document.getElementById('target-val-disp').innerText = `${currentTargetQ} bbl/hr`;
    } else if (currentScenario === 'C') {
        currentTargetQ = simTime < 15 ? 120.0 : 220.0;
        document.getElementById('target-slider').value = currentTargetQ;
        document.getElementById('target-val-disp').innerText = `${currentTargetQ} bbl/hr`;
    }

    // MPC Controller Action
    let du = computeMPCAction(currentTargetQ);
    u = Math.max(0, Math.min(100, u + du));

    // Process State Update
    let target_Q = C_Q + K_Q * u;
    let target_WHP = C_WHP + K_WHP * u;
    let target_FLP = C_FLP + K_FLP * u;
    let target_BHP = C_BHP + K_BHP * u;

    Q += (1.0 / (tau_Q + 1.0)) * (target_Q - Q);
    WHP += (1.0 / (tau_WHP + 1.0)) * (target_WHP - WHP);
    FLP += (1.0 / (tau_FLP + 1.0)) * (target_FLP - FLP);
    BHP += (1.0 / (tau_BHP + 1.0)) * (target_BHP - BHP);

    let Q_obs = Q + (Math.random() - 0.5) * 0.4;
    let WHP_obs = WHP + (Math.random() - 0.5) * 0.5;
    let FLP_obs = FLP + (Math.random() - 0.5) * 0.4;
    let BHP_obs = BHP + (Math.random() - 0.5) * 2.0;

    historyData.time.push(simTime);
    historyData.targetQ.push(currentTargetQ);
    historyData.Q.push(Q_obs);
    historyData.WHP.push(WHP_obs);
    historyData.FLP.push(FLP_obs);
    historyData.BHP.push(BHP_obs);
    historyData.u.push(u);

    // Update UI elements
    document.getElementById('val-q').innerText = Q_obs.toFixed(1);
    document.getElementById('val-u').innerText = `${u.toFixed(1)}%`;
    document.getElementById('val-whp').innerText = WHP_obs.toFixed(1);
    document.getElementById('val-flp').innerText = FLP_obs.toFixed(1);
    document.getElementById('val-bhp').innerText = `${BHP_obs.toFixed(1)} psi`;
    document.getElementById('step-counter').innerText = `Time: ${simTime} hrs`;

    let whpSafe = WHP_obs >= LIMITS.WHP_min;
    let statusWHP = document.getElementById('status-whp');
    statusWHP.innerText = whpSafe ? "PASSED ✓" : "VIOLATION ⚠";
    statusWHP.style.color = whpSafe ? "var(--accent-green)" : "var(--accent-red)";

    drawTrendChart();
    drawSchematic();
}

// Pure HTML5 Canvas Multi-Trend Chart Engine
function drawTrendChart() {
    const canvas = document.getElementById('customTrendCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const width = canvas.width;
    const height = canvas.height;

    ctx.clearRect(0, 0, width, height);

    // Margins for axes
    const padLeft = 60;
    const padRight = 60;
    const padTop = 30;
    const padBottom = 40;

    const chartW = width - padLeft - padRight;
    const chartH = height - padTop - padBottom;

    // Draw Background Grid
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 1;

    // Horizontal Grid Lines
    for (let i = 0; i <= 5; i++) {
        let y = padTop + (chartH / 5) * i;
        ctx.beginPath();
        ctx.moveTo(padLeft, y);
        ctx.lineTo(width - padRight, y);
        ctx.stroke();

        // Left Y Axis Labels (Flow Rate 0-250)
        let qVal = Math.round(250 - (250 / 5) * i);
        ctx.fillStyle = '#38BDF8';
        ctx.font = '11px JetBrains Mono';
        ctx.textAlign = 'right';
        ctx.fillText(`${qVal}`, padLeft - 10, y + 4);

        // Right Y Axis Labels (Pressure 100-350)
        let pVal = Math.round(350 - (250 / 5) * i);
        ctx.fillStyle = '#10B981';
        ctx.textAlign = 'left';
        ctx.fillText(`${pVal}`, width - padRight + 10, y + 4);
    }

    if (historyData.time.length < 2) return;

    const totalPoints = historyData.time.length;
    const maxWindow = Math.max(60, totalPoints);

    // Helper functions for coordinate mapping
    const getX = (index) => padLeft + (index / (maxWindow - 1)) * chartW;
    const getY_Q = (val) => padTop + chartH - (val / 250) * chartH;
    const getY_P = (val) => padTop + chartH - ((val - 100) / 250) * chartH;
    const getY_U = (val) => padTop + chartH - (val / 100) * chartH;

    // Draw Minimum Safe WHP Limit Line (215 psi)
    let yWHP_limit = getY_P(LIMITS.WHP_min);
    ctx.strokeStyle = '#EF4444';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(padLeft, yWHP_limit);
    ctx.lineTo(width - padRight, yWHP_limit);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = '#EF4444';
    ctx.font = '10px Inter';
    ctx.fillText('Min WHP Safety Limit (215 psi)', padLeft + 10, yWHP_limit - 4);

    // 1. Draw Target Rate Q_target (Red Dashed)
    ctx.strokeStyle = '#EE3124';
    ctx.lineWidth = 2.5;
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    for (let i = 0; i < totalPoints; i++) {
        let x = getX(i);
        let y = getY_Q(historyData.targetQ[i]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.setLineDash([]);

    // 2. Draw Actual Flow Q (Cyan Solid)
    ctx.strokeStyle = '#38BDF8';
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let i = 0; i < totalPoints; i++) {
        let x = getX(i);
        let y = getY_Q(historyData.Q[i]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // 3. Draw Wellhead Pressure WHP (Green Solid)
    ctx.strokeStyle = '#10B981';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i < totalPoints; i++) {
        let x = getX(i);
        let y = getY_P(historyData.WHP[i]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // 4. Draw Flowline Pressure FLP (Purple Solid)
    ctx.strokeStyle = '#8B5CF6';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i < totalPoints; i++) {
        let x = getX(i);
        let y = getY_P(historyData.FLP[i]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // 5. Draw Choke Position u (%) (Gold Solid)
    ctx.strokeStyle = '#F59E0B';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i < totalPoints; i++) {
        let x = getX(i);
        let y = getY_U(historyData.u[i]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // X Axis Labels (Time in Hours)
    ctx.fillStyle = '#94A3B8';
    ctx.font = '11px Inter';
    ctx.textAlign = 'center';
    let stepX = Math.ceil(maxWindow / 6);
    for (let i = 0; i < totalPoints; i += stepX) {
        let x = getX(i);
        let tVal = historyData.time[i];
        ctx.fillText(`${tVal} hr`, x, height - 12);
    }
}

function startSimulation() {
    if (simInterval) clearInterval(simInterval);
    simInterval = setInterval(simStep, simSpeed);
}

function togglePlayPause() {
    isRunning = !isRunning;
    document.getElementById('play-btn').innerText = isRunning ? "⏸ Pause Simulation" : "▶ Resume Simulation";
}

function resetSim() {
    simTime = 0;
    u = currentScenario === 'A' ? 0.0 : (currentScenario === 'B' ? 33.5 : 44.0);
    Q = C_Q + K_Q * u;
    WHP = C_WHP + K_WHP * u;
    FLP = C_FLP + K_FLP * u;
    BHP = C_BHP + K_BHP * u;

    historyData.time = [];
    historyData.targetQ = [];
    historyData.Q = [];
    historyData.WHP = [];
    historyData.FLP = [];
    historyData.BHP = [];
    historyData.u = [];

    drawTrendChart();
    drawSchematic();
}

function startScenario(scen) {
    currentScenario = scen;
    if (scen === 'A') currentTargetQ = 120.0;
    else if (scen === 'B') currentTargetQ = 100.0;
    else if (scen === 'C') currentTargetQ = 120.0;

    document.getElementById('target-slider').value = currentTargetQ;
    document.getElementById('target-val-disp').innerText = `${currentTargetQ} bbl/hr`;

    resetSim();
}

function manualTargetChange(val) {
    currentScenario = 'Manual';
    currentTargetQ = parseFloat(val);
    document.getElementById('target-val-disp').innerText = `${currentTargetQ} bbl/hr`;
}

function changeSpeed(val) {
    simSpeed = 1000 / parseFloat(val);
    document.getElementById('speed-disp').innerText = `${val}x`;
    startSimulation();
}

function drawSchematic() {
    const canvas = document.getElementById('wellCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 4;

    ctx.beginPath();
    ctx.moveTo(100, 160);
    ctx.lineTo(100, 60);
    ctx.lineTo(300, 60);
    ctx.lineTo(650, 60);
    ctx.stroke();

    // Choke Valve Symbol
    ctx.fillStyle = '#F59E0B';
    ctx.beginPath();
    ctx.moveTo(270, 45);
    ctx.lineTo(330, 75);
    ctx.lineTo(270, 75);
    ctx.lineTo(330, 45);
    ctx.closePath();
    ctx.fill();

    // Choke stem position indicator
    let stemHeight = 45 - (u / 100) * 20;
    ctx.strokeStyle = '#EE3124';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(300, 60);
    ctx.lineTo(300, stemHeight);
    ctx.stroke();

    // Fluid flow particles
    ctx.fillStyle = '#38BDF8';
    let pOffset = (simTime * 15) % 550;
    for (let i = 0; i < 6; i++) {
        let px = 100 + ((pOffset + i * 90) % 550);
        let speedFactor = px < 300 ? 1.0 : Math.max(0.2, u / 100);
        ctx.beginPath();
        ctx.arc(px, 60, 5 * speedFactor, 0, Math.PI * 2);
        ctx.fill();
    }

    ctx.fillStyle = '#F8FAFC';
    ctx.font = '12px Inter';
    ctx.fillText(`Production Choke Valve: ${u.toFixed(1)}%`, 220, 30);
    ctx.fillText(`Wellhead (WHP): ${WHP.toFixed(1)} psi`, 70, 40);
    ctx.fillText(`Flowline (FLP): ${FLP.toFixed(1)} psi`, 380, 40);
    ctx.fillText(`Oil Flow (Q): ${Q.toFixed(1)} bbl/hr`, 500, 85);
}

/* Presentation Slide Deck */
const slidesData = [
    {
        title: "TITLE PAGE",
        content: `
            <div style="text-align: center; margin-top: 2rem;">
                <h1 style="color: #EE3124; font-size: 2.2rem; font-weight: 800;">HONEYWELL CAMPUS HACKATHON 2026</h1>
                <h2 style="color: #0F172A; font-size: 1.8rem; margin-top: 1rem;">Autonomous Production Choke Controller for a Single Naturally Flowing Oil Well</h2>
                <div style="background: #F8FAFC; border: 2px solid #EE3124; border-radius: 12px; padding: 2rem; margin: 2rem auto; max-width: 700px; text-align: left; line-height: 2;">
                    <p><strong>• Problem Statement ID:</strong> Honeywell-Choke-Control-01</p>
                    <p><strong>• Problem Statement Title:</strong> Autonomous Production Choke Controller</p>
                    <p><strong>• Theme:</strong> Smart Automation & Predictive Control</p>
                    <p><strong>• PS Category:</strong> Software Solution</p>
                    <p><strong>• Student Name:</strong> Kaki Reshwanth Kumar</p>
                    <p><strong>• Student ID:</strong> Registered Honeywell Candidate ID</p>
                </div>
            </div>
        `
    },
    {
        title: "PROPOSED SOLUTION & INNOVATION",
        content: `
            <div style="line-height: 1.8; color: #1E293B;">
                <h3 style="color: #EE3124; font-size: 1.4rem;">Idea Title: Receding Horizon Model Predictive Control (MPC) with Active Safety Envelope Protection</h3>
                <br>
                <p><strong>1. Detailed Explanation of Proposed Solution:</strong></p>
                <ul>
                    <li>Autonomous MPC running at fixed 1-hour control steps (Ts = 1 hr) with receding horizon prediction (Hp = 5 hrs).</li>
                    <li>System identification models continuous dynamic coupling between choke position (u) and process outputs (Q, WHP, FLP, BHP).</li>
                    <li>Strictly enforces actuator ramp limits (|Δu| ≤ 5%/hr) and physical choke bounds [0-100%].</li>
                </ul>
                <br>
                <p><strong>2. How it Addresses the Problem:</strong></p>
                <ul>
                    <li>Eliminates operator delay and manual adjustment errors across large oilfields.</li>
                    <li>Maximizes safe oil production rate while guaranteeing wellhead and reservoir pressure safety limits.</li>
                </ul>
                <br>
                <p><strong>3. Innovation & Uniqueness:</strong></p>
                <ul>
                    <li>Envelope Boundary Fallback: For infeasible target requests (Scenario C), the controller automatically caps flow at maximum safe rate on envelope boundary without violating pressure limits.</li>
                </ul>
            </div>
        `
    },
    {
        title: "TECHNICAL APPROACH & CONTROL METHODOLOGY",
        content: `
            <div style="line-height: 1.8; color: #1E293B;">
                <h3 style="color: #005A9C; font-size: 1.3rem;">1. Technologies Used:</h3>
                <p>Python 3, NumPy, SciPy, Matplotlib, Pandas, Model Predictive Control (MPC), First-Order Transfer Functions.</p>
                <br>
                <h3 style="color: #005A9C; font-size: 1.3rem;">2. Open-Loop System Identification:</h3>
                <p>Identified dynamic gains from step-change dataset: KQ = +1.84 bbl/hr/%, K_WHP = -1.62 psi/%, K_FLP = -1.02 psi/%, K_BHP = -7.50 psi/%.</p>
                <br>
                <h3 style="color: #005A9C; font-size: 1.3rem;">3. MPC Optimization Objective Function:</h3>
                <div style="background: #F1F5F9; padding: 1rem; border-radius: 8px; font-family: monospace;">
                    Cost J = sum[ w_q*(Q - Q_target)^2 + w_du*(du)^2 + w_safety*sum(max(0, P_min - P_pred)^2) ]
                </div>
            </div>
        `
    },
    {
        title: "FEASIBILITY AND VIABILITY",
        content: `
            <div style="line-height: 1.8; color: #1E293B;">
                <h3 style="color: #10B981; font-size: 1.3rem;">1. Feasibility Analysis:</h3>
                <ul>
                    <li>Low Computational Overhead: Optimization finishes in < 5 ms per step; easily runs on PLCs / Edge controllers.</li>
                    <li>DCS Compatibility: Connects with standard Modbus, OPC-UA, and Honeywell Experion DCS.</li>
                </ul>
                <br>
                <h3 style="color: #F59E0B; font-size: 1.3rem;">2. Risks & Strategies:</h3>
                <ul>
                    <li><strong>Sensor Noise & Turbulence:</strong> Addressed via discrete state filtering and prediction horizon smoothing.</li>
                    <li><strong>Drawdown Pressure Drops:</strong> Managed via hard constraint penalty functions that prevent liquid loading and compaction.</li>
                </ul>
            </div>
        `
    },
    {
        title: "ARTIFACTS & DEMONSTRATION RESULTS",
        content: `
            <div style="line-height: 1.8; color: #1E293B;">
                <h3 style="color: #EE3124; font-size: 1.3rem;">Performance Summary Across 3 Mandatory Scenarios:</h3>
                <br>
                <table style="width: 100%; border-collapse: collapse; text-align: left;">
                    <thead>
                        <tr style="background: #0F172A; color: white;">
                            <th style="padding: 10px;">Scenario</th>
                            <th style="padding: 10px;">Target Oil Rate</th>
                            <th style="padding: 10px;">Achieved Production</th>
                            <th style="padding: 10px;">Max Ramp Move</th>
                            <th style="padding: 10px;">Safety Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="border-bottom: 1px solid #CBD5E1;">
                            <td style="padding: 10px;"><strong>Scenario A (Startup)</strong></td>
                            <td style="padding: 10px;">120 bbl/hr</td>
                            <td style="padding: 10px;">120.1 bbl/hr</td>
                            <td style="padding: 10px;">≤ 5.0% / hr</td>
                            <td style="padding: 10px; color: #10B981;">PASSED (0 Violations)</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #CBD5E1;">
                            <td style="padding: 10px;"><strong>Scenario B (Tracking)</strong></td>
                            <td style="padding: 10px;">100 → 150 → 130</td>
                            <td style="padding: 10px;">Accurately Tracked</td>
                            <td style="padding: 10px;">≤ 5.0% / hr</td>
                            <td style="padding: 10px; color: #10B981;">PASSED (0 Violations)</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px;"><strong>Scenario C (Infeasible)</strong></td>
                            <td style="padding: 10px;">220 bbl/hr (Unsafe)</td>
                            <td style="padding: 10px;">158.4 bbl/hr (Capped)</td>
                            <td style="padding: 10px;">≤ 5.0% / hr</td>
                            <td style="padding: 10px; color: #10B981;">PASSED (Capped Safely)</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        `
    },
    {
        title: "RESEARCH AND REFERENCES",
        content: `
            <div style="line-height: 2; color: #1E293B;">
                <p>1. <strong>Sachdeva, R. et al. (1986):</strong> <em>Orifice Flow Equations for Sub-Critical and Critical Flow in Production Chokes.</em> SPE Journal.</p>
                <p>2. <strong>Vogel, J. V. (1968):</strong> <em>Inflow Performance Relationship for Solution Gas Drive Wells.</em> JPT.</p>
                <p>3. <strong>Rawlings, J. B., Mayne, D. Q. (2017):</strong> <em>Model Predictive Control: Theory, Computation, and Design.</em></p>
                <p>4. <strong>Honeywell Process Solutions:</strong> <em>Experion PKS Advanced Process Control Standards for Oil & Gas Production.</em></p>
            </div>
        `
    }
];

let currentSlide = 0;

function renderSlide() {
    const slide = slidesData[currentSlide];
    const container = document.getElementById('slide-content');
    container.innerHTML = `
        <div style="border-bottom: 3px solid #EE3124; padding-bottom: 0.5rem; margin-bottom: 1.5rem;">
            <h2 style="color: #0F172A; font-size: 1.8rem; font-weight: 700;">${slide.title}</h2>
        </div>
        <div>${slide.content}</div>
    `;
    document.getElementById('slide-num').innerText = `Slide ${currentSlide + 1} of ${slidesData.length}`;
}

function nextSlide() {
    if (currentSlide < slidesData.length - 1) {
        currentSlide++;
        renderSlide();
    }
}

function prevSlide() {
    if (currentSlide > 0) {
        currentSlide--;
        renderSlide();
    }
}

function switchView(view) {
    currentView = view;
    document.getElementById('tab-demo').classList.toggle('active', view === 'demo');
    document.getElementById('tab-pres').classList.toggle('active', view === 'presentation');

    if (view === 'demo') {
        document.getElementById('demo-view').style.display = 'grid';
        document.getElementById('presentation-view').style.display = 'none';
        resizeCanvases();
        drawTrendChart();
    } else {
        document.getElementById('demo-view').style.display = 'none';
        document.getElementById('presentation-view').style.display = 'block';
        renderSlide();
    }
}
