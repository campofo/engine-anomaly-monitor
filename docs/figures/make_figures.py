"""Generate thesis figures as PNGs (matplotlib, no external renderers)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Circle
from matplotlib.lines import Line2D

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif", "Times New Roman"],
    "font.size": 11,
})

C_SENSOR = "#DDEBF7"
C_PROC = "#E2EFDA"
C_ML = "#FCE4D6"
C_IO = "#FFF2CC"
C_DEC = "#F8CBAD"
EDGE = "#333333"
OUT = "/Users/a2.0/august/docs/figures/"


def box(ax, cx, cy, w, h, text, fc, fontsize=10.5, bold=False, rounded=True):
    style = "round,pad=0.02,rounding_size=0.12" if rounded else "square,pad=0.02"
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                boxstyle=style, linewidth=1.3, edgecolor=EDGE, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize,
            wrap=True, fontweight="bold" if bold else "normal")


def diamond(ax, cx, cy, w, h, text, fc=C_DEC, fontsize=9.5):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, linewidth=1.3, edgecolor=EDGE, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize)


def arrow(ax, x1, y1, x2, y2, label=None, ls="-", lw=1.5, rad=0.0, lp=0.5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                 arrowstyle="-|>", mutation_scale=14, lw=lw, color=EDGE,
                 linestyle=ls, connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text(x1 + (x2 - x1) * lp, y1 + (y2 - y1) * lp + 0.12, label,
                ha="center", va="bottom", fontsize=8.5, style="italic", color="#444")


def finish(ax, xlim, ylim, fname, title=None):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    if title:
        ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT + fname, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print("wrote", fname)


# ---------- Figure 1: System Architecture ----------
fig, ax = plt.subplots(figsize=(9, 4.2))
box(ax, 1.5, 3.3, 2.4, 1.0, "Sensors\nMPU6050 (vibration)\nDS18B20 (temperature)", C_SENSOR)
box(ax, 4.7, 3.3, 2.4, 1.0, "Edge Device\nESP32 (MicroPython)\ndata acquisition", C_SENSOR)
box(ax, 7.9, 3.3, 2.4, 1.0, "Processing Backend\nfiltering, FFT,\nfeature extraction", C_PROC)
box(ax, 7.9, 1.1, 2.4, 1.0, "Anomaly Detection\nIsolation Forest /\nAutoencoder", C_ML)
box(ax, 4.7, 1.1, 2.4, 1.0, "User Interface\nDashboard & Alerts\n(Streamlit)", C_IO)
arrow(ax, 2.7, 3.3, 3.5, 3.3)
arrow(ax, 5.9, 3.3, 6.7, 3.3, label="Wi-Fi / MQTT")
arrow(ax, 7.9, 2.8, 7.9, 1.6)
arrow(ax, 6.7, 1.1, 5.9, 1.1)
finish(ax, (0.1, 9.3), (0.4, 4.1), "fig_architecture.png")

# ---------- Figure 2: Hardware Wiring ----------
fig, ax = plt.subplots(figsize=(8.5, 5.2))
box(ax, 4.6, 2.6, 2.2, 3.2, "ESP32\nDevKit v1", C_SENSOR, bold=True)
# pin labels on ESP32 right edge
pins = [("3V3", 3.9), ("GND", 3.4), ("GPIO21 (SDA)", 2.9), ("GPIO22 (SCL)", 2.4), ("GPIO4", 1.9)]
for name, y in pins:
    ax.plot(5.7, y, "s", color=EDGE, ms=5)
    ax.text(5.55, y, name, ha="right", va="center", fontsize=8.5)
box(ax, 8.4, 3.4, 2.0, 1.3, "MPU6050\nVCC  GND\nSDA  SCL", C_PROC, fontsize=9)
box(ax, 8.4, 1.3, 2.0, 1.1, "DS18B20\nVDD  GND  DATA", C_ML, fontsize=9)
# wires MPU6050
arrow(ax, 7.4, 3.7, 5.75, 3.9, lw=1.2); ax.text(6.6, 4.02, "VCC-3V3", fontsize=7.5, style="italic")
arrow(ax, 7.4, 3.5, 5.75, 3.4, lw=1.2); ax.text(6.6, 3.5, "GND", fontsize=7.5, style="italic")
arrow(ax, 7.4, 3.2, 5.75, 2.9, lw=1.2); ax.text(6.5, 2.95, "SDA-GPIO21", fontsize=7.5, style="italic")
arrow(ax, 7.4, 3.0, 5.75, 2.4, lw=1.2); ax.text(6.4, 2.4, "SCL-GPIO22", fontsize=7.5, style="italic")
# wires DS18B20
arrow(ax, 7.4, 1.5, 5.75, 3.85, lw=1.2, rad=-0.25); ax.text(6.7, 1.75, "VDD-3V3", fontsize=7.5, style="italic")
arrow(ax, 7.4, 1.3, 5.75, 3.38, lw=1.2, rad=-0.15); ax.text(6.9, 1.28, "GND", fontsize=7.5, style="italic")
arrow(ax, 7.4, 1.1, 5.75, 1.9, lw=1.2); ax.text(6.4, 1.05, "DATA-GPIO4", fontsize=7.5, style="italic")
# pull-up resistor note
ax.text(8.4, 0.45, "4.7 kΩ pull-up:\nDATA → 3V3", ha="center", va="center", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFFFF", ec="#999"))
finish(ax, (2.0, 9.6), (0.0, 4.4), "fig_wiring.png")

# ---------- Figure 3: Firmware Acquisition Flowchart ----------
fig, ax = plt.subplots(figsize=(5.6, 9.2))
cx = 2.8
steps = [
    (9.3, "Start (power-on)", C_IO, "oval"),
    (8.3, "Connect Wi-Fi\n& sync clock (NTP)", C_PROC, "box"),
    (7.3, "Connect to MQTT broker", C_PROC, "box"),
    (6.3, "Start temperature conversion", C_SENSOR, "box"),
    (5.3, "Read accelerometer sample\n(50 Hz)", C_SENSOR, "box"),
]
for y, txt, fc, kind in steps:
    if kind == "oval":
        ax.add_patch(FancyBboxPatch((cx - 1.3, y - 0.32), 2.6, 0.64,
                     boxstyle="round,pad=0.02,rounding_size=0.3", ec=EDGE, fc=fc, lw=1.3))
        ax.text(cx, y, txt, ha="center", va="center", fontsize=9.5, fontweight="bold")
    else:
        box(ax, cx, y, 2.7, 0.7, txt, fc, fontsize=9.5)
for y1, y2 in [(9.0, 8.65), (7.95, 7.65), (6.95, 6.65), (5.95, 5.65)]:
    arrow(ax, cx, y1, cx, y2)
diamond(ax, cx, 4.2, 2.4, 1.0, "128 samples\ncollected?")
arrow(ax, cx, 4.95, cx, 4.72)
# no -> loop back to sample
ax.add_patch(FancyArrowPatch((cx + 1.2, 4.2), (cx + 2.0, 4.2), arrowstyle="-", lw=1.5, color=EDGE))
ax.add_patch(FancyArrowPatch((cx + 2.0, 4.2), (cx + 2.0, 5.3), arrowstyle="-", lw=1.5, color=EDGE))
arrow(ax, cx + 2.0, 5.3, cx + 1.35, 5.3)
ax.text(cx + 2.05, 4.7, "No", fontsize=9, style="italic")
box(ax, cx, 3.2, 2.7, 0.7, "Read temperature\n(once per window)", C_SENSOR, fontsize=9.5)
ax.text(cx + 0.15, 3.75, "Yes", fontsize=9, style="italic")
arrow(ax, cx, 3.7, cx, 3.55)
box(ax, cx, 2.2, 2.7, 0.7, "Build JSON window\n(128 samples + temp)", C_PROC, fontsize=9.5)
arrow(ax, cx, 2.85, cx, 2.55)
box(ax, cx, 1.2, 2.7, 0.7, "Publish to MQTT\nengine/<id>/telemetry", C_IO, fontsize=9.5)
arrow(ax, cx, 1.85, cx, 1.55)
# loop back to next window
ax.add_patch(FancyArrowPatch((cx - 1.35, 1.2), (cx - 2.3, 1.2), arrowstyle="-", lw=1.5, color=EDGE))
ax.add_patch(FancyArrowPatch((cx - 2.3, 1.2), (cx - 2.3, 6.3), arrowstyle="-", lw=1.5, color=EDGE))
arrow(ax, cx - 2.3, 6.3, cx - 1.35, 6.3)
ax.text(cx - 2.25, 3.7, "next window", fontsize=8.5, style="italic", rotation=90)
finish(ax, (0.2, 5.4), (0.7, 9.8), "fig_firmware_flow.png")

# ---------- Figure 4: Signal-Processing Pipeline ----------
fig, ax = plt.subplots(figsize=(10, 3.8))
box(ax, 1.2, 2.0, 1.9, 1.0, "Raw 3-axis\nvibration signal\n(x, y, z)", C_SENSOR, fontsize=9)
box(ax, 3.5, 2.0, 1.9, 1.0, "Butterworth\nband-pass filter\n(remove DC + noise)", C_PROC, fontsize=9)
box(ax, 5.8, 2.0, 1.7, 1.0, "Windowing\n(128 samples)", C_PROC, fontsize=9)
box(ax, 8.1, 3.0, 2.2, 0.95, "Time-domain\nmean, std, RMS, p-p,\nskewness, kurtosis", C_ML, fontsize=8.5)
box(ax, 8.1, 1.0, 2.2, 0.95, "Frequency-domain (FFT)\ndominant freq,\nspectral & band energy", C_ML, fontsize=8.5)
box(ax, 11.0, 2.0, 1.9, 1.0, "Feature vector\n(35 features\nper window)", C_IO, fontsize=9)
arrow(ax, 2.15, 2.0, 2.55, 2.0)
arrow(ax, 4.45, 2.0, 4.95, 2.0)
arrow(ax, 6.65, 2.0, 6.95, 2.3)
arrow(ax, 6.65, 2.0, 6.95, 1.7)
arrow(ax, 9.2, 3.0, 10.0, 2.3)
arrow(ax, 9.2, 1.0, 10.0, 1.7)
finish(ax, (0.1, 12.1), (0.3, 3.7), "fig_feature_pipeline.png")

# ---------- Figure 5: ML Train / Infer Pipeline ----------
fig, ax = plt.subplots(figsize=(10, 5.0))
ax.text(0.2, 4.35, "Training (offline, normal data only)", fontsize=10, fontweight="bold", color="#375623")
box(ax, 1.6, 3.5, 2.1, 0.9, "Normal-operation\nwindows", C_SENSOR, fontsize=9)
box(ax, 4.3, 3.5, 2.0, 0.9, "Feature\nextraction", C_PROC, fontsize=9)
box(ax, 6.9, 3.5, 2.1, 0.9, "Fit Isolation Forest\n(learn normal)", C_ML, fontsize=9)
box(ax, 9.5, 3.5, 2.0, 0.9, "Trained model\n+ threshold", C_IO, fontsize=9, bold=True)
arrow(ax, 2.65, 3.5, 3.3, 3.5)
arrow(ax, 5.3, 3.5, 5.85, 3.5)
arrow(ax, 7.95, 3.5, 8.5, 3.5)
ax.text(0.2, 2.15, "Inference (live monitoring)", fontsize=10, fontweight="bold", color="#843C0C")
box(ax, 1.6, 1.3, 2.1, 0.9, "Live telemetry\nwindow", C_SENSOR, fontsize=9)
box(ax, 4.3, 1.3, 2.0, 0.9, "Feature\nextraction", C_PROC, fontsize=9)
box(ax, 6.9, 1.3, 2.1, 0.9, "Score window\n(anomaly score)", C_ML, fontsize=9)
diamond(ax, 9.5, 1.3, 1.9, 1.1, "score >\nthreshold?")
arrow(ax, 2.65, 1.3, 3.3, 1.3)
arrow(ax, 5.3, 1.3, 5.85, 1.3)
arrow(ax, 7.95, 1.3, 8.55, 1.3)
# model feeds inference scoring
arrow(ax, 9.5, 3.05, 7.4, 1.75, ls="--")
ax.text(9.65, 2.4, "apply model", fontsize=8, style="italic", color="#444")
box(ax, 9.5, -0.15, 1.7, 0.6, "ALERT", C_DEC, fontsize=9.5, bold=True)
arrow(ax, 9.5, 0.75, 9.5, 0.18); ax.text(9.65, 0.45, "Yes", fontsize=8.5, style="italic")
box(ax, 11.6, 1.3, 1.5, 0.6, "Normal", C_PROC, fontsize=9)
arrow(ax, 10.45, 1.3, 10.85, 1.3); ax.text(10.5, 1.45, "No", fontsize=8.5, style="italic")
finish(ax, (0.1, 12.6), (-0.6, 4.6), "fig_ml_pipeline.png")

print("all figures done")
