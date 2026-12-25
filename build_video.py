#!/usr/bin/env python3
import asyncio, os, subprocess, json
import edge_tts, ssl, aiohttp
import edge_tts.communicate as _ec
_ec.SSL_CTX = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE'))

BASE = os.path.dirname(os.path.abspath(__file__))
SCENES = [
 ("01-hook.png", "You have stablecoins, but zero gas token. Your money is right there, and still stuck. This holiday playbook shows three TokenPocket transfer moves that fix exactly that."),
 ("02-overview.png", "Move one: pay Solana fees with a supported token. Move two: alternative fee payment on EVM networks and TRON. Move three: eligible free transfers, plus a daily TRON subsidy."),
 ("03-solana.png", "On Solana, start your transfer, open the network fee payment method, and select a supported token to cover the fee. Review the exact amount due on screen before you confirm. No SOL top-up run first."),
 ("04-evm-tron.png", "The same idea covers Ethereum, BNB Chain, Base, Polygon, Arbitrum, and TRON. On TRON, for example, you can pay the network fee with USDT or USDD where supported. Some EVM networks may first prompt an EIP-7702 smart account upgrade."),
 ("05-free.png", "Better still, eligible routes get two free transfers a day. Ethereum with EURC. BNB Chain with USDT, USDC, USD1, or U. Polygon with USDT, USDC, or DAI. And Base with EURC or USDC. Free means the screen says Gas-Free, Free, or zero."),
 ("06-tron-subsidy.png", "On TRON, claim before you send. Open your TRON wallet, tap Transfer, tap Subsidy, then Claim. It may cover up to one hundred percent of the fee, but the daily pool is limited and first-come, first-served."),
 ("07-checklist.png", "Before confirming, run the ten-second checklist. Same network, same token, correct address. Fee line free, or an amount you accept. Quota or subsidy actually applied. And never share your recovery phrase."),
 ("08-cta.png", "Send stablecoins. Skip the gas hunt. Try it in TokenPocket, check the fee on screen, and read the official guides linked below. Happy holidays, and happy transferring."),
]

def dur(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","json",path])
    return float(json.loads(out)["format"]["duration"])

def srt_ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

async def main():
    os.makedirs(f"{BASE}/audio", exist_ok=True)
    segs=[]; t=0.0; srt=[]
    for i,(frame,text) in enumerate(SCENES,1):
        mp3=f"{BASE}/audio/{i:02d}.mp3"
        if not os.path.exists(mp3):
            await edge_tts.Communicate(text, "en-US-AriaNeural", rate="+4%", proxy=os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY"), connector=aiohttp.TCPConnector(ssl=ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE")))).save(mp3)
        d=dur(mp3)+0.45
        segs.append((frame,mp3,d,text))
        srt.append(f"{i}\n{srt_ts(t)} --> {srt_ts(t+d-0.2)}\n{text}\n")
        t+=d; print(i, round(d,2), text[:50])
    print("TOTAL", round(t,2))
    open(f"{BASE}/captions.srt","w").write("\n".join(srt))
    # per-scene clips with burned caption (drawtext via textfile, wrapped)
    import textwrap
    clips=[]
    for i,(frame,mp3,d,text) in enumerate(segs,1):
        cap="\n".join(textwrap.wrap(text, 66))
        open(f"{BASE}/audio/cap{i:02d}.txt","w").write(cap)
        clip=f"{BASE}/audio/clip{i:02d}.mp4"; clips.append(clip)
        vf=(f"scale=1920:1080,drawbox=x=0:y=ih-216:w=iw:h=216:color=black@0.72:t=fill,"
            f"drawtext=fontfile=/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf:textfile={BASE}/audio/cap{i:02d}.txt:"
            f"fontsize=34:fontcolor=white:x=(w-text_w)/2:y=h-192:line_spacing=10")
        subprocess.check_call(["ffmpeg","-y","-v","error","-loop","1","-i",f"{BASE}/frames/{frame}",
            "-i",mp3,"-vf",vf,"-c:v","libx264","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k",
            "-af","apad=pad_dur=0.45","-t",str(d),clip])
    lst=f"{BASE}/audio/list.txt"
    open(lst,"w").write("".join(f"file '{c}'\n" for c in clips))
    out=f"{BASE}/tokenpocket-holiday-playbook.mp4"
    subprocess.check_call(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,
        "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",out])
    print(out, round(dur(out),2), os.path.getsize(out))

asyncio.run(main())
