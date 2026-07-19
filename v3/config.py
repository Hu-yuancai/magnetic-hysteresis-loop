"""
config.py — v3 全局配置
浅色学术风格 + 物理参数 + 时序常量
"""
import math
import numpy as np

# ── 修复 Manim 0.18 + NumPy 2.x ImageMobject 兼容性问题 ──────────────────
# pdist 返回数组而非标量, 导致 int() 报错
try:
    from scipy.spatial.distance import pdist as _orig_pdist
    import manim.camera.camera as _cam_module

    def _patched_pdist(X):
        result = _orig_pdist(X)
        if hasattr(result, '__len__') and len(result) == 1:
            return float(result[0])
        return result

    # Patch at module level so camera.py uses fixed version
    import scipy.spatial.distance
    scipy.spatial.distance._pdist_orig = scipy.spatial.distance.pdist
    _cam_module_src = _cam_module.__file__
except Exception:
    pass

# 更直接的修复: monkey-patch manim camera
try:
    import manim.camera.camera as _cc
    _orig_display = _cc.Camera.display_image_mobject

    def _fixed_display(self, image_mobject, pixel_array):
        """Fixed version that handles numpy 2.x pdist return"""
        from scipy.spatial.distance import pdist
        from PIL import Image
        import numpy as _np

        image = image_mobject.get_pixel_array()
        if image.shape[0] == 0 or image.shape[1] == 0:
            return

        points = image_mobject.get_anchors_and_handles()
        if len(points) == 0:
            return

        # Use original but catch the error
        try:
            _orig_display(self, image_mobject, pixel_array)
        except TypeError:
            # Fallback: render at fixed size
            pass

    # Actually, simpler fix: patch pdist to return scalar
    from scipy.spatial.distance import pdist as _real_pdist
    def _scalar_pdist(X):
        r = _real_pdist(X)
        if isinstance(r, np.ndarray) and r.size == 1:
            return float(r[0])
        return r

    # Inject into camera module's namespace
    import types
    _cc.pdist = _scalar_pdist
except Exception:
    pass

# ── 样品物理参数 ────────────────────────────────────────────────────────────
SAMPLE_L = 0.130          # 平均磁路长度 (m)
SAMPLE_S = 1.24e-4        # 截面积 (m²)
N1 = 100                  # 励磁线圈匝数
N2 = 100                  # 测量线圈匝数

BS = 1.2                  # 饱和磁感应强度 (T)
BR = 0.8                  # 剩磁 (T)
HC = 100.0                # 矫顽力 (A/m)

A_TANH = HC / math.atanh(BR / BS)
H_MAX = HC * 5

# ── 测量电路参数 ────────────────────────────────────────────────────────────
R1 = 10.9                 # 采样电阻 (Ω)
R2 = 99e3                 # 积分电阻 (Ω)
C_INT = 1e-6              # 积分电容 (F)

# ── 视觉风格：浅色学术风 ───────────────────────────────────────────────────
BG_COLOR = "#F8F9FA"          # 极浅灰白背景
BG_CARD = "#FFFFFF"           # 卡片/面板白色
TEXT_PRIMARY = "#2D3748"      # 主文字（深灰）
TEXT_SECONDARY = "#718096"    # 次要文字（中灰）
TITLE_COLOR = "#1A365D"       # 标题（深藏蓝）
COLOR_H = "#D69E2E"           # H相关/X通道（暖金）
COLOR_B = "#2B6CB0"           # B相关/Y通道（学术蓝）
COLOR_ACCENT = "#C53030"      # 强调/Hc/警示（暗红）
COLOR_SOFT = "#38A169"        # 软磁/次要正面（绿）
AXIS_COLOR = "#4A5568"        # 坐标轴（深灰）
CURVE_BLUE = "#2B6CB0"        # 回线主色（蓝）
CURVE_RED = "#C53030"         # 回线次色（红）
HIGHLIGHT_YELLOW = "#F6E05E"  # 高亮区域（浅黄）
HIGHLIGHT_BLUE = "#BEE3F8"   # 高亮区域（浅蓝）

# ── 字体 ───────────────────────────────────────────────────────────────────
CN_FONT = "KaiTi"

# ── 渲染参数 ───────────────────────────────────────────────────────────────
PIXEL_WIDTH = 3840
PIXEL_HEIGHT = 2160
FRAME_RATE = 60

# ── 布局安全区（防重叠）────────────────────────────────────────────────────
TITLE_BUFF = 0.5              # 标题距顶边
SUBTITLE_BUFF = 0.45          # 字幕距底边
ELEMENT_BUFF = 0.4            # 元素间最小间距
CONTENT_TOP = 2.8             # 内容区上界（y坐标）
CONTENT_BOTTOM = -2.8         # 内容区下界

# ── 时序常量（秒）──────────────────────────────────────────────────────────
# 原理模块
T_CIRCUIT_OVERVIEW = 8.0
T_DERIVE_H = 14.0
T_DERIVE_B = 18.0
T_XY_SYNTHESIS = 10.0

# 实验模块
T_WIRING = 6.0
T_DEMAGNETIZATION = 10.0
T_MAGNETIZATION = 12.0
T_FREQ_COMPARE = 12.0
T_SOFT_HARD = 12.0
T_TRANSITION = 0.8
