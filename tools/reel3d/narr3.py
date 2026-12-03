import json,glob,io,numpy as np,soundfile as sf,sys
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
cards=json.load(open(sys.argv[1])); SPK=int(sys.argv[2]); outspec=sys.argv[3]; outvo=sys.argv[4]
ort=Onnxruntime.load_once(filename=glob.glob('/home/claude/tts/voicevox_onnxruntime-linux-x64-1.17.3/lib/libvoicevox_onnxruntime.so*')[0])
syn=Synthesizer(ort,OpenJtalk('/home/claude/tts/open_jtalk_dic_utf_8-1.11'))
with VoiceModelFile.open('/home/claude/tts/15.vvm') as m: syn.load_voice_model(m)
SR=44100;clips=[]
for c in cards:
  q=syn.create_audio_query(c['say'].replace('…',''),SPK);q.speed_scale=1.18;q.intonation_scale=1.12;q.pre_phoneme_length=0.03;q.post_phoneme_length=0.03
  a,sr=sf.read(io.BytesIO(syn.synthesis(q,SPK)))
  a=np.interp(np.arange(int(len(a)*SR/sr))*sr/SR,np.arange(len(a)),a); a=a/np.abs(a).max()*0.9
  c['d']=round(max(1.25,len(a)/SR+0.32),2); clips.append(a)
T=sum(c['d'] for c in cards); vo=np.zeros(int(T*SR)+SR); t=0
for c,a in zip(cards,clips):
  s=int((t+0.08)*SR); vo[s:s+len(a)]+=a; t+=c['d']
vo=vo[:int(T*SR)]; sf.write(outvo,vo,SR); json.dump(cards,open(outspec,'w'),ensure_ascii=False,indent=1); print('total',T)
