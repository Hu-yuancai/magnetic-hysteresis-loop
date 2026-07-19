"""
render_all.py — v3 渲染脚本
分别渲染各段场景, 然后用 ffmpeg 拼接

用法:
  py -3.12 render_all.py          # 低画质预览(854x480)
  py -3.12 render_all.py --hq     # 高画质(3840x2160)
"""
import os
import sys
import subprocess

SCENES = [
    # 第一幕: 认识仪器
    ("scenes/s1a_instrument_overview.py", "S1aInstrumentOverview"),
    ("scenes/s1b_panel_annotation.py", "S1bPanelAnnotation"),
    ("scenes/s1c_coil_flux.py", "S1cCoilFlux"),
    # 第二幕: 磁滞回线原理
    ("scenes/s2a_magnetization.py", "S2aMagnetization"),
    ("scenes/s2b_hysteresis_formation.py", "S2bHysteresisFormation"),
    ("scenes/s2c_basic_curve_demag.py", "S2cBasicCurveDemag"),
    ("scenes/s2d_soft_hard.py", "S2dSoftHard"),
    # 第三幕: 测量原理
    ("scenes/s3a_circuit_overview.py", "S3aCircuitOverview"),
    ("scenes/s3b_derive_H.py", "S3bDeriveH"),
    ("scenes/s3c_derive_B.py", "S3cDeriveB"),
    ("scenes/s3d_four_waveforms.py", "S3dFourWaveforms"),
    # 第四幕: 实验操作与参数影响
    ("scenes/s4a_operation_steps.py", "S4aOperationSteps"),
    ("scenes/s4b_amplitude_effect.py", "S4bAmplitudeEffect"),
    ("scenes/s4c_freq_compare.py", "S4cFreqCompare"),
    ("scenes/s4d_distortion_analysis.py", "S4dDistortionAnalysis"),
    ("scenes/s4e_material_switch.py", "S4eMaterialSwitch"),
]


def main():
    hq = "--hq" in sys.argv
    quality = "-qh" if hq else "-ql"
    # config.py 强制设定了 3840x2160 60fps，输出目录始终是 2160p60
    res_dir = "2160p60"

    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    output_files = []

    for script_path, class_name in SCENES:
        print(f"\n{'='*60}")
        print(f"  渲染: {class_name}")
        print(f"{'='*60}")

        cmd = [
            "py", "-3.12", "-m", "manim",
            quality, "--disable_caching",
            script_path, class_name
        ]
        result = subprocess.run(cmd, capture_output=False)
        if result.returncode != 0:
            print(f"  [ERROR] {class_name} 渲染失败! 跳过...")
            continue

        # 找到输出文件
        scene_name = os.path.splitext(os.path.basename(script_path))[0]
        video_path = os.path.join(
            "media", "videos", scene_name, res_dir, f"{class_name}.mp4")
        if os.path.exists(video_path):
            output_files.append(video_path)
            print(f"  [OK] {video_path}")
        else:
            print(f"  [WARN] 找不到输出: {video_path}")

    if not output_files:
        print("\n没有成功渲染的文件!")
        return

    # 写 concat 文件
    concat_file = "concat_list.txt"
    with open(concat_file, "w", encoding="utf-8") as f:
        for vf in output_files:
            f.write(f"file '{vf}'\n")

    # 拼接
    output_name = "full_video_v3.mp4"
    print(f"\n{'='*60}")
    print(f"  拼接为: {output_name}")
    print(f"{'='*60}")

    concat_cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_file, "-c", "copy", output_name
    ]
    subprocess.run(concat_cmd)

    if os.path.exists(output_name):
        size_mb = os.path.getsize(output_name) / 1024 / 1024
        print(f"\n  完成! {output_name} ({size_mb:.1f} MB)")
    else:
        print("\n  拼接失败, 请检查 ffmpeg 是否可用")


if __name__ == "__main__":
    main()
