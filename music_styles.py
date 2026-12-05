import numpy as np, wave
SR = 44100
def _piano(m, L):
    f = 440*2**((m-69)/12); t = np.arange(int(SR*L))/SR
    return np.exp(-t*2.2)*np.minimum(1,t*200)*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))
def _guitar(m, L):  # Karplus-Strong plucked string
    f = 440*2**((m-69)/12); N = int(SR/f); n = int(SR*L)
    buf = np.random.uniform(-1,1,N); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % N]; buf[i % N] = 0.996*0.5*(buf[i % N]+buf[(i+1) % N])
    return out*np.minimum(1, np.arange(n)/40)
def _soft_guitar(m, L):
    f = 440*2**((m-69)/12); N = int(SR/f); n = int(SR*L)
    buf = np.convolve(np.random.uniform(-1,1,N), np.ones(8)/8, 'same'); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % N]; buf[i % N] = 0.995*0.5*(buf[i % N]+buf[(i+1) % N])
    return out*np.minimum(1, np.arange(n)/300)
STYLES = {
 "soft_guitar_d": dict(voice=_soft_guitar, bpm=66, chords=[[50,54,57,62],[47,50,54,59],[43,47,50,55],[45,49,52,57]], pat=[0,1,2,3,2,1,2,1]),
 "soft_guitar_g": dict(voice=_soft_guitar, bpm=70, chords=[[55,59,62,67],[52,55,59,64],[48,52,55,60],[50,54,57,62]], pat=[0,1,2,3,2,1,2,1]),
 "soft_guitar_c": dict(voice=_soft_guitar, bpm=64, chords=[[48,52,55,60],[45,48,52,57],[41,45,48,53],[43,47,50,55]], pat=[0,2,1,3,1,2,1,2]),
 "guitar_g":  dict(voice=_guitar, bpm=84, chords=[[55,59,62,67],[52,55,59,64],[48,52,55,60],[50,54,57,62]], pat=[0,2,1,3,2,1,3,2]),
 "piano_am":  dict(voice=_piano,  bpm=64, chords=[[57,60,64,69],[53,57,60,65],[48,52,55,60],[55,59,62,67]], pat=[0,1,2,3,2,1,2,1]),
 "guitar_d":  dict(voice=_guitar, bpm=92, chords=[[50,54,57,62],[47,50,54,59],[55,59,62,67],[57,61,64,69]], pat=[0,3,2,3,1,3,2,3]),
}
def render(style, path, dur):
    s = STYLES[style]; tot = int(SR*dur); out = np.zeros(tot); beat = 60/s["bpm"]/2
    cache = {}
    def note(m, L):
        k = (m, L)
        if k not in cache: cache[k] = s["voice"](m, L)
        return cache[k]
    pos, i = 0.0, 0
    while pos < dur:
        ch = s["chords"][(i//8) % 4]; k = int(pos*SR)
        if i % 8 == 0:
            b = note(ch[0]-12, 3.5)*.5; out[k:k+len(b)] += b[:tot-k]
        n = note(ch[s["pat"][i % 8]], 2.5)*.3; out[k:k+len(n)] += n[:tot-k]
        pos += beat; i += 1
    for dl, g in [(0.083,.3),(0.131,.22),(0.197,.15)]:
        d = int(dl*SR); out[d:] += out[:-d]*g
    fd = SR*3; out[-fd:] *= np.linspace(1,0,fd); out[:SR] *= np.linspace(0,1,SR)
    out = out/np.abs(out).max()*0.5
    pcm = (np.repeat(out[:,None],2,1)*32767).astype(np.int16)
    with wave.open(path,"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
