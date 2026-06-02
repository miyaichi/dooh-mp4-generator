import os
import tempfile

import gradio as gr

from image_to_mp4 import image_to_mp4


def convert(image_path: str, duration: float, fps: int, crf: int):
    if image_path is None:
        raise gr.Error("画像をアップロードしてください。")

    out_fd, out_path = tempfile.mkstemp(suffix=".mp4")
    os.close(out_fd)

    success = image_to_mp4(image_path, out_path, duration, fps, crf)
    if not success:
        os.unlink(out_path)
        raise gr.Error("MP4の生成に失敗しました。画像ファイルを確認してください。")

    return out_path


demo = gr.Interface(
    fn=convert,
    inputs=[
        gr.Image(type="filepath", label="画像（JPG / PNG）"),
        gr.Slider(minimum=1, maximum=60, value=3, step=1, label="長さ（秒）"),
        gr.Slider(minimum=24, maximum=60, value=30, step=1, label="フレームレート（FPS）"),
        gr.Slider(minimum=0, maximum=51, value=23, step=1, label="品質（CRF）― 低いほど高品質"),
    ],
    outputs=gr.Video(label="生成された MP4"),
    title="DOOH テスト用 MP4 生成ツール",
    description="静止画（JPG / PNG）に経過時間オーバーレイを付けた MP4 を生成します。",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
    )
