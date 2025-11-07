import os
import subprocess
import wave

# ====== 配置 ======
INPUT_DIR = r"E:\Unreal_Project\FPSTut\Sound"  # ⚙️ 修改为你的音频目录
OUTPUT_DIR = os.path.join(INPUT_DIR, "fixed")  # 修复后文件保存位置
FFMPEG_EXE = "ffmpeg"  # 如果没加入环境变量，改成 ffmpeg.exe 的绝对路径
# ==================

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def check_wav_properties(file_path):
    try:
        with wave.open(file_path, "rb") as w:
            channels = w.getnchannels()
            sample_rate = w.getframerate()
            sample_width = w.getsampwidth() * 8
            frames = w.getnframes()
            duration = frames / sample_rate
            return {
                "channels": channels,
                "sample_rate": sample_rate,
                "bit_depth": sample_width,
                "duration": duration,
                "valid": True,
            }
    except Exception as e:
        return {"valid": False, "error": str(e)}

def fix_wav(file_path, output_path):
    cmd = [
        FFMPEG_EXE,
        "-y",
        "-i", file_path,
        "-ar", "48000",        # 采样率
        "-ac", "1",            # 单声道
        "-acodec", "pcm_s16le",# 16-bit PCM
        output_path
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 转换失败: {file_path}\n{e.stderr}")
        return False

# 扫描目录
report = []
for root, _, files in os.walk(INPUT_DIR):
    for f in files:
        if f.lower().endswith(".wav"):
            full_path = os.path.join(root, f)
            info = check_wav_properties(full_path)
            if not info["valid"]:
                print(f"⚠️ 无法读取: {f} -> {info['error']}")
                continue

            print(f"🎧 检测 {f} | {info['channels']}ch {info['sample_rate']}Hz {info['bit_depth']}bit")

            if info["channels"] != 1 or info["sample_rate"] != 48000 or info["bit_depth"] != 16:
                fixed_path = os.path.join(OUTPUT_DIR, f)
                ok = fix_wav(full_path, fixed_path)
                status = "✅ 已修复" if ok else "❌ 修复失败"
            else:
                status = "✔️ 已符合标准"
                fixed_path = None

            report.append({
                "file": f,
                "channels": info["channels"],
                "sample_rate": info["sample_rate"],
                "bit_depth": info["bit_depth"],
                "duration": round(info["duration"], 2),
                "status": status,
                "output": fixed_path,
            })

# 输出报告
print("\n===== 检测报告 =====")
for r in report:
    print(f"{r['file']:<30} | {r['channels']}ch {r['sample_rate']}Hz {r['bit_depth']}bit | {r['status']}")

print(f"\n🎯 输出目录: {OUTPUT_DIR}")
