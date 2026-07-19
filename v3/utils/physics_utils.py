"""
physics_utils.py — 物理计算工具函数
B-H曲线模型、频率相关回线
"""
import numpy as np
from config import BS, BR, HC, A_TANH, H_MAX


def bh_upper(H):
    """上支磁滞回线 B(H)"""
    return BS * float(np.tanh((H + HC) / A_TANH))


def bh_lower(H):
    """下支磁滞回线 B(H)"""
    return BS * float(np.tanh((H - HC) / A_TANH))


def bh_initial(H):
    """初始磁化曲线（从原点出发）"""
    return BS * float(np.tanh(H / (A_TANH * 0.6)))


FREQ_DATA = {
    25:  {"Bs": 0.354, "Br": 0.256, "Hc": 44.78},
    50:  {"Bs": 0.387, "Br": 0.269, "Hc": 61.24},
    100: {"Bs": 0.396, "Br": 0.306, "Hc": 85.81},
    150: {"Bs": 0.335, "Br": 0.284, "Hc": 93.44},
}


def frequency_loop_points(freq, n_points=200, h_range=None):
    """不同频率下的磁滞回线点集 — 基于实测数据
    使用统一H范围避免回线交叉
    """
    if freq in FREQ_DATA:
        d = FREQ_DATA[freq]
        bs_f, br_f, hc_f = d["Bs"], d["Br"], d["Hc"]
    else:
        hc_f = HC * (1.0 + 0.003 * freq)
        bs_f, br_f = BS, BR

    a_f = hc_f / np.arctanh(br_f / bs_f)
    if h_range is None:
        h_max_f = 500.0
    else:
        h_max_f = h_range
    H_arr = np.linspace(-h_max_f, h_max_f, n_points)
    B_upper = bs_f * np.tanh((H_arr + hc_f) / a_f)
    B_lower = bs_f * np.tanh((H_arr - hc_f) / a_f)
    return H_arr, B_upper, B_lower


def make_noise_table(rows, cols, seed=42):
    """生成磁畴初始随机角度表"""
    rng = np.random.default_rng(seed)
    return rng.uniform(-np.pi, np.pi, (rows, cols))
