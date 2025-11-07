import struct, sys

def read_wav_header(filename):
    with open(filename, 'rb') as f:
        riff = f.read(12)
        chunk_id, chunk_size, format = struct.unpack('<4sI4s', riff)

        if chunk_id != b'RIFF' or format != b'WAVE':
            print("❌ 不是标准 RIFF/WAVE 文件")
            return

        print(f"✅ RIFF header OK, size={chunk_size}")
        fmt_chunk_found = False
        data_chunk_found = False

        while True:
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            subchunk_id, subchunk_size = struct.unpack('<4sI', hdr)
            subchunk_id = subchunk_id.decode('ascii', errors='ignore')

            if subchunk_id == 'fmt ':
                fmt_chunk_found = True
                fmt_data = f.read(subchunk_size)
                fmt_fields = struct.unpack('<HHIIHH', fmt_data[:16])
                audio_format, num_channels, sample_rate, byte_rate, block_align, bits_per_sample = fmt_fields
                print(f"🎛️ fmt chunk:")
                print(f"  格式代码: {audio_format} ({'PCM' if audio_format == 1 else '非PCM'})")
                print(f"  声道数: {num_channels}")
                print(f"  采样率: {sample_rate} Hz")
                print(f"  位深: {bits_per_sample}-bit")

                if subchunk_size > 16:
                    cb_extra = struct.unpack('<H', fmt_data[16:18])[0]
                    print(f"  ⚠️ 额外fmt字节: {cb_extra}")
                else:
                    print(f"  ✅ 无额外fmt字节")

            elif subchunk_id == 'data':
                data_chunk_found = True
                print(f"🎵 data chunk: 大小 {subchunk_size} 字节")
                break  # 后面一般没别的关键内容
            else:
                f.seek(subchunk_size, 1)

        if not fmt_chunk_found:
            print("❌ 缺少 fmt chunk")
        if not data_chunk_found:
            print("❌ 缺少 data chunk")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python check_wav_header.py <文件路径>")
    else:
        read_wav_header(sys.argv[1])
