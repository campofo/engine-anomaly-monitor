"""Signal processing & feature extraction (proposal §6.3).

Turns one telemetry window (see ``docs/payload-schema.md``) into a flat feature
vector suitable for the Phase-3 unsupervised anomaly model. Per vibration axis
we compute time-domain statistics and FFT-based frequency-domain features, after
a Butterworth band-pass that removes DC/gravity drift and high-frequency noise.
"""

import numpy as np
from scipy import signal as sp_signal
from scipy import stats

from backend import config


def bandpass_filter(x, fs, low=None, high=None, order=None):
    """Zero-phase Butterworth band-pass. Returns the filtered signal.

    Falls back to mean-removal if the window is too short to filter or the band
    is degenerate, so feature extraction never crashes on odd inputs.
    """
    low = config.FILTER_LOW_HZ if low is None else low
    high = config.FILTER_HIGH_HZ if high is None else high
    order = config.FILTER_ORDER if order is None else order

    x = np.asarray(x, dtype=float)
    nyq = fs / 2.0
    high = min(high, nyq * 0.99)
    # Not enough samples for filtfilt padding, or invalid band -> just detrend.
    if len(x) < 3 * (order + 1) or not (0 < low < high < nyq):
        return x - np.mean(x)

    sos = sp_signal.butter(order, [low, high], btype="band", fs=fs, output="sos")
    return sp_signal.sosfiltfilt(sos, x)


def time_domain_features(x):
    x = np.asarray(x, dtype=float)
    return {
        "mean": float(np.mean(x)),
        "std": float(np.std(x)),
        "rms": float(np.sqrt(np.mean(x * x))),
        "ptp": float(np.ptp(x)),
        "skew": float(stats.skew(x)),
        "kurtosis": float(stats.kurtosis(x)),  # Fisher: 0 for a normal distribution
    }


def freq_domain_features(x, fs, n_bands=3):
    """FFT-based features: dominant frequency, spectral energy, band energies."""
    x = np.asarray(x, dtype=float)
    x = x - np.mean(x)  # drop DC so it can't dominate the dominant-frequency pick
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    mag = np.abs(np.fft.rfft(x))

    feats = {"spectral_energy": float(np.sum(mag * mag))}

    if len(mag) > 1:
        dom_idx = int(np.argmax(mag[1:]) + 1)  # skip DC bin
        feats["dominant_freq"] = float(freqs[dom_idx])
    else:
        feats["dominant_freq"] = 0.0

    # Energy split into equal-width frequency bands up to Nyquist.
    nyq = fs / 2.0
    edges = np.linspace(0.0, nyq, n_bands + 1)
    power = mag * mag
    for b in range(n_bands):
        sel = (freqs >= edges[b]) & (freqs < edges[b + 1])
        feats["band_energy_%d" % b] = float(np.sum(power[sel]))
    return feats


def extract_features(payload):
    """Extract a flat feature dict from a telemetry payload.

    Keys: metadata (device_id, ts_ms, engine_state, test_condition),
    ``temperature_c``, and ``accel_<axis>_<feature>`` for each of x/y/z.
    """
    fs = float(payload["sample_rate_hz"])
    features = {
        "device_id": payload.get("device_id"),
        "ts_ms": payload.get("ts_ms"),
        "engine_state": payload.get("engine_state"),
        "test_condition": payload.get("test_condition"),
        "temperature_c": payload.get("temperature_c"),
    }

    for axis in ("x", "y", "z"):
        raw = payload["accel"][axis]
        filtered = bandpass_filter(raw, fs)
        prefix = "accel_%s_" % axis
        for name, value in time_domain_features(filtered).items():
            features[prefix + name] = value
        for name, value in freq_domain_features(filtered, fs).items():
            features[prefix + name] = value

    return features
