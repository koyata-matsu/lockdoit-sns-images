# Predy風 3Dリール（Lock Do It）
- scene2.html: three.js の舞台（チャコール背景・鏡の床・セージ色の人形）。状態 st: desk/glow/gauge/chart/pulse/think/door/lock/end/cal/two/book/stairs
- 台本: cards*.json（text=画面の文字, say=ナレーション）
- 手順（/home/claude/reel3d で）: npm i three@0.170.0 → bash tools/setup_tts.sh →
  python3 narr3.py cards.json 13 v.json vo.wav（VOICEVOX 青山龍星ノーマル・1.18倍）→ . ./srv.sh →
  PAGE=scene2.html python3 cap.py v.json outdir → python3 bgm.py v.json bgm.wav → 声とBGM(0.28)を混ぜて ffmpeg concat
- キャプションに「VOICEVOX:青山龍星」必須
