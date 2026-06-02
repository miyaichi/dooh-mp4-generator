#!/usr/bin/env python3
"""
静止画（JPG/PNG）をMP4動画に変換するスクリプト

使用例:
    python image_to_mp4.py input.jpg output.mp4
    python image_to_mp4.py input.png output.mp4 --duration 5 --crf 23
"""

import argparse
import platform
import subprocess
import sys
from pathlib import Path


def image_to_mp4(
    input_image: str,
    output_video: str,
    duration: float = 3.0,
    fps: int = 30,
    crf: int = 23
) -> bool:
    """
    静止画をMP4動画に変換する

    Args:
        input_image: 入力画像ファイルのパス（JPG/PNG）
        output_video: 出力動画ファイルのパス（MP4）
        duration: 動画の長さ（秒）
        fps: フレームレート
        crf: Constant Rate Factor（0-51、低いほど高品質、23がデフォルト）

    Returns:
        bool: 変換が成功した場合True、失敗した場合False
    """
    input_path = Path(input_image)
    output_path = Path(output_video)

    # 入力ファイルの存在確認
    if not input_path.exists():
        print(f"エラー: 入力ファイルが見つかりません: {input_image}", file=sys.stderr)
        return False

    # 入力ファイルの拡張子確認
    if input_path.suffix.lower() not in ['.jpg', '.jpeg', '.png']:
        print(f"エラー: サポートされていないファイル形式です: {input_path.suffix}", file=sys.stderr)
        print("対応形式: .jpg, .jpeg, .png", file=sys.stderr)
        return False

    # ffmpegコマンドの構築
    # -loop 1: 入力画像をループ
    # -i: 入力ファイル
    # -t: 動画の長さ
    # -c:v libx264: H.264コーデックを使用
    # -crf: 品質設定（18-28が推奨、23がデフォルト）
    # -pix_fmt yuv420p: 互換性の高いピクセルフォーマット
    # -vf "scale=...:flags=lanczos": 色空間を保持しながらスケーリング
    # -vf "drawtext": 経過秒数を右下に表示
    # -colorspace: 色空間の指定（sRGBを維持）
    # -color_primaries, -color_trc: 色特性の保持
    # -movflags +faststart: Web再生最適化

    # ビデオフィルター: スケーリング + 経過秒数表示
    # drawtext パラメータ:
    #   - text: 経過時間を秒単位で小数点以下2位まで表示
    #     %{eif:floor(t):d} - 整数部分
    #     %{eif:floor(mod(t*100,100)):d:2} - 小数部分（2桁ゼロパディング）
    #   - fontsize=32: フォントサイズ
    #   - fontcolor=white: 白色のテキスト
    #   - x=w-tw-10: 右端から10ピクセルの位置（tw=テキスト幅）
    #   - y=h-th-10: 下端から10ピクセルの位置（th=テキスト高さ）
    #   - box=1: テキストの背景ボックスを表示
    #   - boxcolor=black@0.5: 半透明の黒背景
    #   - boxborderw=5: 背景ボックスの余白
    #   - fontfile: システムフォントを指定
    system = platform.system()

    # システムに応じたフォントファイルパスを設定
    if system == 'Darwin':  # macOS
        fontfile = '/System/Library/Fonts/Helvetica.ttc'
    elif system == 'Linux':
        fontfile = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    else:  # Windows
        fontfile = 'C\\:/Windows/Fonts/arial.ttf'

    video_filter = (
        'scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,'
        f"drawtext=text='%{{eif\\:floor(t)\\:d}}.%{{eif\\:floor(mod(t*100\\,100))\\:d\\:2}}s':fontsize=32:fontcolor=white:"
        f'fontfile={fontfile}:'
        'x=10:y=10:box=1:boxcolor=black@0.5:boxborderw=5'
    )

    ffmpeg_cmd = [
        'ffmpeg',
        '-y',  # 出力ファイルを上書き
        '-loop', '1',
        '-i', str(input_path),
        '-t', str(duration),
        '-r', str(fps),
        '-c:v', 'libx264',
        '-crf', str(crf),
        '-pix_fmt', 'yuv420p',
        '-vf', video_filter,
        '-colorspace', 'bt709',
        '-color_primaries', 'bt709',
        '-color_trc', 'iec61966-2-1',  # sRGB
        '-movflags', '+faststart',
        str(output_path)
    ]

    print(f"入力ファイル: {input_image}")
    print(f"出力ファイル: {output_video}")
    print(f"動画の長さ: {duration}秒")
    print(f"フレームレート: {fps} fps")
    print(f"品質設定 (CRF): {crf}")
    print("\n変換を開始します...")

    try:
        # ffmpegを実行
        result = subprocess.run(
            ffmpeg_cmd,
            check=True,
            capture_output=True,
            text=True
        )
        print("\n変換が完了しました！")
        return True

    except subprocess.CalledProcessError as e:
        print(f"\nエラー: 変換に失敗しました", file=sys.stderr)
        print(f"詳細: {e.stderr}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("\nエラー: ffmpegが見つかりません", file=sys.stderr)
        print("ffmpegをインストールしてください:", file=sys.stderr)
        print("  macOS: brew install ffmpeg", file=sys.stderr)
        print("  Ubuntu/Debian: sudo apt install ffmpeg", file=sys.stderr)
        print("  Windows: https://ffmpeg.org/download.html", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(
        description='静止画（JPG/PNG）をMP4動画に変換します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  %(prog)s input.jpg output.mp4
  %(prog)s input.png output.mp4 --duration 5
  %(prog)s image.jpg video.mp4 --duration 10 --fps 60 --crf 18
        """
    )

    parser.add_argument(
        'input_image',
        help='入力画像ファイル（JPG/PNG）'
    )

    parser.add_argument(
        'output_video',
        help='出力動画ファイル（MP4）'
    )

    parser.add_argument(
        '--duration',
        type=float,
        default=3.0,
        help='動画の長さ（秒）（デフォルト: 3.0）'
    )

    parser.add_argument(
        '--fps',
        type=int,
        default=30,
        help='フレームレート（デフォルト: 30）'
    )

    parser.add_argument(
        '--crf',
        type=int,
        default=23,
        choices=range(0, 52),
        metavar='[0-51]',
        help='品質設定（0-51、低いほど高品質、デフォルト: 23）'
    )

    args = parser.parse_args()

    # 変換実行
    success = image_to_mp4(
        args.input_image,
        args.output_video,
        args.duration,
        args.fps,
        args.crf
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
