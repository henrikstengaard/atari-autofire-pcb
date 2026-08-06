#!/usr/bin/env python3
"""
Atari Autofire PCB — Full GitHub project generator
Produces: Gerbers, SVG images (concept + PCB renders), README, BOM, schematic
"""
import os, math, zipfile, json
from datetime import datetime, timezone

ROOT = "/home/claude/atari-autofire-pcb"
GERB = f"{ROOT}/hardware/gerbers"
IMGS = f"{ROOT}/docs/images"
SRC  = f"{ROOT}/src"

# ── coordinate helpers ──────────────────────────────────────────────────
SCALE = 100000
def g(mm): return str(int(round(mm * SCALE)))
def flash(x,y): return f"X{g(x)}Y{g(y)}D03*\n"
def move(x,y):  return f"X{g(x)}Y{g(y)}D02*\n"
def draw(x,y):  return f"X{g(x)}Y{g(y)}D01*\n"

def hdr(name):
    return (f"%TF.FileFunction,{name}*%\n%TF.FilePolarity,Positive*%\n"
            f"%FSLAX56Y56*%\n%MOMM*%\n")
def footer(): return "M02*\n"
def ap_circle(n,d): return f"%ADD{n}C,{d:.4f}*%\n"
def ap_rect(n,x,y): return f"%ADD{n}R,{x:.4f}X{y:.4f}*%\n"

BW, BH = 28.0, 18.0
IC_X,IC_Y    = 10.0,10.0
Q1_X,Q1_Y    = 17.0, 5.5
D1_X,D1_Y    =  7.0, 5.5
RV1_X,RV1_Y  = 21.5,10.0
R1_X,R1_Y    = 14.5,14.5
R2_X,R2_Y    = 17.0, 9.0
R3_X,R3_Y    = 25.0,14.0
R4_X,R4_Y    = 25.0,10.5
C1_X,C1_Y    = 21.5,14.5
C2_X,C2_Y    = 14.5,11.5
SW1_X,SW1_Y  =  7.5,14.5
LED_X,LED_Y  = 25.5, 5.5
J1_X,J1_Y    =  2.5, 9.0
MH = [(2.0,2.0),(26.0,2.0),(2.0,16.0),(26.0,16.0)]

# ═══════════════════════════════════════════════════════════════════
# GERBER FILES (same logic as before, inline)
# ═══════════════════════════════════════════════════════════════════
def gen_fcu():
    f=hdr("Copper,L1,Top")
    f+=ap_circle(10,0.25);f+=ap_circle(11,0.35);f+=ap_circle(12,0.55)
    f+=ap_circle(13,0.80);f+=ap_circle(14,1.60);f+=ap_circle(15,1.00)
    f+=ap_rect(21,2.0,2.6);f+=ap_circle(22,1.80);f+=ap_circle(23,2.20)
    f+="D21*\n"
    for mx,my in MH: f+=flash(mx,my)
    f+="D11*\n"
    f+=move(2.0,15.5);f+=draw(26.5,15.5)
    f+=move(2.0,2.8);f+=draw(26.5,2.8)
    f+="D10*\n"
    f+=move(IC_X+3.81,IC_Y+3.81);f+=draw(IC_X+3.81,15.5)
    f+=move(C2_X,C2_Y+1.0);f+=draw(C2_X,15.5)
    f+=move(R4_X,R4_Y+1.0);f+=draw(R4_X,15.5)
    f+=move(IC_X-3.81,IC_Y-3.81);f+=draw(IC_X-3.81,2.8)
    f+=move(Q1_X,Q1_Y-2.0);f+=draw(Q1_X,2.8)
    f+=move(C1_X,C1_Y-2.0);f+=draw(C1_X,2.8)
    f+=move(J1_X+1.5,J1_Y+1.27);f+=draw(D1_X-1.0,J1_Y+1.27)
    f+=draw(D1_X-1.0,IC_Y-1.27);f+=draw(IC_X-3.81,IC_Y-1.27)
    f+=move(IC_X+1.27,IC_Y-1.27);f+=draw(IC_X+3.5,IC_Y-1.27)
    f+=draw(R2_X-0.8,R2_Y);f+=draw(R2_X+0.8,R2_Y)
    f+=draw(Q1_X-1.0,Q1_Y+0.9)
    f+=move(Q1_X,Q1_Y+2.0);f+=draw(D1_X+1.0,Q1_Y+2.5)
    f+=draw(D1_X-1.0,Q1_Y+2.5);f+=draw(J1_X+1.5,J1_Y+3.81)
    f+=move(Q1_X,Q1_Y+2.0);f+=draw(LED_X,LED_Y-0.5)
    f+=move(LED_X,LED_Y+0.5);f+=draw(R3_X-0.8,R3_Y)
    f+=draw(R3_X+0.8,R3_Y);f+=draw(R3_X,2.8)
    f+=move(RV1_X-1.2,RV1_Y);f+=draw(IC_X+3.81,IC_Y+1.27)
    f+="D11*\n"
    f+=move(R1_X-0.8,R1_Y);f+=draw(R1_X+0.8,R1_Y)
    f+=move(R1_X,R1_Y+0.8);f+=draw(R1_X,15.5)
    f+="D10*\n"
    f+=move(R1_X,R1_Y-0.8);f+=draw(IC_X+3.81,IC_Y+2.54)
    f+=move(SW1_X,SW1_Y+0.8);f+=draw(SW1_X,15.5)
    f+=move(SW1_X,SW1_Y-0.8);f+=draw(SW1_X,2.8)
    f+=move(SW1_X+1.0,SW1_Y);f+=draw(IC_X-3.81,IC_Y+3.81)
    f+="D22*\n"
    for i in range(4):
        f+=flash(IC_X-3.81,IC_Y-3.81+i*2.54)
        f+=flash(IC_X+3.81,IC_Y+3.81-i*2.54)
    f+="D13*\n"
    f+=flash(Q1_X-1.27,Q1_Y-1.5);f+=flash(Q1_X,Q1_Y+1.5);f+=flash(Q1_X+1.27,Q1_Y-1.5)
    for rx,ry in [(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)]:
        f+=flash(rx-2.5,ry);f+=flash(rx+2.5,ry)
    f+=flash(C1_X,C1_Y-1.0);f+=flash(C1_X,C1_Y+1.0)
    f+="D12*\n"
    f+=flash(C2_X-1.0,C2_Y);f+=flash(C2_X+1.0,C2_Y)
    f+="D13*\n"
    f+=flash(D1_X-2.5,D1_Y);f+=flash(D1_X+2.5,D1_Y)
    f+=flash(LED_X,LED_Y-0.5);f+=flash(LED_X,LED_Y+0.5)
    for dx in[-2.0,0,2.0]: f+=flash(SW1_X+dx,SW1_Y)
    for dx in[-2.0,0,2.0]: f+=flash(RV1_X+dx,RV1_Y-2.5)
    f+="D23*\n"
    for i in range(9): f+=flash(J1_X,J1_Y-4*1.27+i*1.27)
    f+="D15*\n"
    for vx,vy in[(5.0,9.0),(10.0,8.0),(19.0,16.0)]: f+=flash(vx,vy)
    f+=footer()
    return f

def gen_edge():
    f=hdr("Profile,NP")
    f+=ap_circle(10,0.1)
    f+="D10*\n"
    f+=move(0.5,0);f+=draw(BW-0.5,0)
    f+=move(BW,0.5);f+=draw(BW,BH-0.5)
    f+=move(BW-0.5,BH);f+=draw(0.5,BH)
    f+=move(0,BH-0.5);f+=draw(0,0.5)
    f+=footer()
    return f

def gen_fmask():
    f=hdr("SolderMask,Top")
    f+=ap_circle(10,1.10);f+=ap_circle(11,1.00);f+=ap_circle(12,0.80);f+=ap_circle(13,2.30)
    f+="D10*\n"
    for i in range(4):
        f+=flash(IC_X-3.81,IC_Y-3.81+i*2.54)
        f+=flash(IC_X+3.81,IC_Y+3.81-i*2.54)
    f+="D11*\n"
    for dx,dy in[(-1.27,-1.5),(0,1.5),(1.27,-1.5)]: f+=flash(Q1_X+dx,Q1_Y+dy)
    for rx,ry in[(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)]:
        f+=flash(rx-2.5,ry);f+=flash(rx+2.5,ry)
    f+=flash(C1_X,C1_Y-1.0);f+=flash(C1_X,C1_Y+1.0)
    f+="D12*\n"
    f+=flash(C2_X-1.0,C2_Y);f+=flash(C2_X+1.0,C2_Y)
    f+="D11*\n"
    f+=flash(D1_X-2.5,D1_Y);f+=flash(D1_X+2.5,D1_Y)
    f+=flash(LED_X,LED_Y-0.5);f+=flash(LED_X,LED_Y+0.5)
    for dx in[-2.0,0,2.0]: f+=flash(SW1_X+dx,SW1_Y);f+=flash(RV1_X+dx,RV1_Y-2.5)
    f+="D13*\n"
    for i in range(9): f+=flash(J1_X,J1_Y-4*1.27+i*1.27)
    f+=footer()
    return f

def gen_bmask():
    f=hdr("SolderMask,Bot")
    f+=ap_circle(10,1.10);f+=ap_circle(11,1.00);f+=ap_circle(12,0.80)
    f+="D10*\n"
    for i in range(4):
        f+=flash(IC_X-3.81,IC_Y-3.81+i*2.54)
        f+=flash(IC_X+3.81,IC_Y+3.81-i*2.54)
    f+="D11*\n"
    for dx,dy in[(-1.27,-1.5),(0,1.5),(1.27,-1.5)]: f+=flash(Q1_X+dx,Q1_Y+dy)
    for rx,ry in[(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)]:
        f+=flash(rx-2.5,ry);f+=flash(rx+2.5,ry)
    f+=flash(C1_X,C1_Y-1.0);f+=flash(C1_X,C1_Y+1.0)
    f+=flash(C2_X-1.0,C2_Y);f+=flash(C2_X+1.0,C2_Y)
    f+=flash(D1_X-2.5,D1_Y);f+=flash(D1_X+2.5,D1_Y)
    f+=flash(LED_X,LED_Y-0.5);f+=flash(LED_X,LED_Y+0.5)
    for dx in[-2.0,0,2.0]: f+=flash(SW1_X+dx,SW1_Y);f+=flash(RV1_X+dx,RV1_Y-2.5)
    f+=footer()
    return f

def gen_bcu():
    f=hdr("Copper,L2,Bot")
    f+=ap_circle(10,0.25);f+=ap_circle(15,1.00)
    f+=ap_rect(21,2.0,2.6);f+=ap_circle(22,1.80)
    f+="%LPD*%\n"
    f+=ap_rect(30,BW-0.5,BH-0.5)
    f+="D30*\n";f+=flash(BW/2,BH/2)
    f+="%LPC*%\n"
    f+=ap_circle(31,1.6);"D31*\n"
    f+="%LPD*%\n"
    f+="D21*\n"
    for mx,my in MH: f+=flash(mx,my)
    f+="D15*\n"
    for vx,vy in[(5.0,9.0),(10.0,8.0),(19.0,16.0)]: f+=flash(vx,vy)
    f+=footer()
    return f

def gen_fsilk():
    f=hdr("Legend,Top")
    f+=ap_circle(10,0.15)
    f+="D10*\n"
    f+=move(IC_X-5.0,IC_Y-5.5);f+=draw(IC_X+5.0,IC_Y-5.5)
    f+=draw(IC_X+5.0,IC_Y+5.5);f+=draw(IC_X-5.0,IC_Y+5.5);f+=draw(IC_X-5.0,IC_Y-5.5)
    f+=move(Q1_X-1.5,Q1_Y-0.5);f+=draw(Q1_X+1.5,Q1_Y-0.5)
    f+=draw(Q1_X+1.5,Q1_Y+1.0);f+=draw(Q1_X-1.5,Q1_Y+1.0);f+=draw(Q1_X-1.5,Q1_Y-0.5)
    f+=move(D1_X-2.0,D1_Y-0.6);f+=draw(D1_X+2.0,D1_Y-0.6)
    f+=draw(D1_X+2.0,D1_Y+0.6);f+=draw(D1_X-2.0,D1_Y+0.6);f+=draw(D1_X-2.0,D1_Y-0.6)
    f+=move(D1_X+1.2,D1_Y-0.6);f+=draw(D1_X+1.2,D1_Y+0.6)
    for rx,ry in[(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)]:
        f+=move(rx-1.5,ry-0.6);f+=draw(rx+1.5,ry-0.6)
        f+=draw(rx+1.5,ry+0.6);f+=draw(rx-1.5,ry+0.6);f+=draw(rx-1.5,ry-0.6)
    f+=move(C1_X-1.4,C1_Y-1.4);f+=draw(C1_X+1.4,C1_Y-1.4)
    f+=draw(C1_X+1.4,C1_Y+1.4);f+=draw(C1_X-1.4,C1_Y+1.4);f+=draw(C1_X-1.4,C1_Y-1.4)
    f+=move(C2_X-1.2,C2_Y-0.8);f+=draw(C2_X+1.2,C2_Y-0.8)
    f+=draw(C2_X+1.2,C2_Y+0.8);f+=draw(C2_X-1.2,C2_Y+0.8);f+=draw(C2_X-1.2,C2_Y-0.8)
    f+=move(SW1_X-3.0,SW1_Y-1.2);f+=draw(SW1_X+3.0,SW1_Y-1.2)
    f+=draw(SW1_X+3.0,SW1_Y+1.2);f+=draw(SW1_X-3.0,SW1_Y+1.2);f+=draw(SW1_X-3.0,SW1_Y-1.2)
    f+=move(RV1_X-2.5,RV1_Y-3.5);f+=draw(RV1_X+2.5,RV1_Y-3.5)
    f+=draw(RV1_X+2.5,RV1_Y+2.5);f+=draw(RV1_X-2.5,RV1_Y+2.5);f+=draw(RV1_X-2.5,RV1_Y-3.5)
    f+=move(LED_X,LED_Y)
    for a in range(0,361,20):
        r=math.radians(a); lx=LED_X+1.2*math.cos(r); ly=LED_Y+1.2*math.sin(r)
        if a==0: f+=move(lx,ly)
        else: f+=draw(lx,ly)
    f+=move(J1_X-1.2,J1_Y-5.5);f+=draw(J1_X+1.2,J1_Y-5.5)
    f+=draw(J1_X+1.2,J1_Y+5.5);f+=draw(J1_X-1.2,J1_Y+5.5);f+=draw(J1_X-1.2,J1_Y-5.5)
    f+=footer()
    return f

def gen_drill():
    holes=[]
    def add(x,y,d,p=True): holes.append((x,y,d,p))
    for mx,my in MH: add(mx,my,3.2,False)
    for i in range(4):
        add(IC_X-3.81,IC_Y-3.81+i*2.54,0.8)
        add(IC_X+3.81,IC_Y+3.81-i*2.54,0.8)
    for dx,dy in[(-1.27,-1.5),(0,1.5),(1.27,-1.5)]: add(Q1_X+dx,Q1_Y+dy,1.0)
    for rx,ry in[(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)]:
        add(rx-2.5,ry,0.8); add(rx+2.5,ry,0.8)
    add(C1_X,C1_Y-1.0,1.0); add(C1_X,C1_Y+1.0,1.0)
    add(C2_X-1.0,C2_Y,0.8); add(C2_X+1.0,C2_Y,0.8)
    add(D1_X-2.5,D1_Y,0.8); add(D1_X+2.5,D1_Y,0.8)
    add(LED_X,LED_Y-0.5,0.8); add(LED_X,LED_Y+0.5,0.8)
    for dx in[-2.0,0,2.0]: add(SW1_X+dx,SW1_Y,1.0); add(RV1_X+dx,RV1_Y-2.5,1.0)
    for i in range(9): add(J1_X,J1_Y-4*1.27+i*1.27,1.0)
    for vx,vy in[(5.0,9.0),(10.0,8.0),(19.0,16.0)]: add(vx,vy,0.3)
    from collections import defaultdict
    pth=defaultdict(list); npth=defaultdict(list)
    for x,y,d,p in holes:
        (pth if p else npth)[d].append((x,y))
    lines=["M48","; Atari Autofire PCB","METRIC,TZ","FMAT,2"]
    tn=1; tm={}
    for d in sorted(pth): lines.append(f"T{tn:02d}C{d:.3f}"); tm[(d,True)]=tn; tn+=1
    for d in sorted(npth): lines.append(f"T{tn:02d}C{d:.3f}"); tm[(d,False)]=tn; tn+=1
    lines+=["% ","G90","G05"]
    for d in sorted(pth):
        lines.append(f"T{tm[(d,True)]:02d}")
        for x,y in sorted(pth[d]):
            lines.append(f"X{int(round(x*1000)):+07d}Y{int(round(y*1000)):+07d}")
    if npth:
        lines.append("; NPTH")
        for d in sorted(npth):
            lines.append(f"T{tm[(d,False)]:02d}")
            for x,y in sorted(npth[d]):
                lines.append(f"X{int(round(x*1000)):+07d}Y{int(round(y*1000)):+07d}")
    lines+=["T00","M30"]
    return "\n".join(lines)+"\n"

def gen_empty(name): return hdr(name)+footer()

# ═══════════════════════════════════════════════════════════════════
# SVG IMAGE GENERATION
# ═══════════════════════════════════════════════════════════════════

def svg_pcb_top():
    """Photorealistic-style PCB top view SVG"""
    S = 20  # scale: 1mm = 20px
    W, H = BW*S, BH*S
    def px(mm): return mm*S
    def py(mm): return (BH-mm)*S  # flip Y

    lines = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <radialGradient id="pad" cx="50%" cy="35%" r="60%">
      <stop offset="0%" stop-color="#ffcc44"/>
      <stop offset="100%" stop-color="#c8860a"/>
    </radialGradient>
    <radialGradient id="via" cx="50%" cy="35%" r="60%">
      <stop offset="0%" stop-color="#ddaa33"/>
      <stop offset="100%" stop-color="#aa7700"/>
    </radialGradient>
    <filter id="shadow" x="-5%" y="-5%" width="115%" height="115%">
      <feDropShadow dx="1" dy="1" stdDeviation="1.5" flood-color="#000" flood-opacity="0.5"/>
    </filter>
    <pattern id="dots" width="{S}" height="{S}" patternUnits="userSpaceOnUse">
      <circle cx="{S/2}" cy="{S/2}" r="0.6" fill="#1e5a1e" opacity="0.5"/>
    </pattern>
  </defs>''']

    # Board body
    lines.append(f'  <rect x="0" y="0" width="{W}" height="{H}" rx="10" fill="#1a4a1a"/>')
    lines.append(f'  <rect x="0" y="0" width="{W}" height="{H}" rx="10" fill="url(#dots)"/>')
    lines.append(f'  <rect x="0" y="0" width="{W}" height="{H}" rx="10" fill="none" stroke="#2d8a2d" stroke-width="2"/>')

    # VCC trace (top)
    lines.append(f'  <line x1="{px(2)}" y1="{py(15.5)}" x2="{px(26.5)}" y2="{py(15.5)}" stroke="#c8860a" stroke-width="7" opacity="0.7"/>')
    # GND trace (bottom)
    lines.append(f'  <line x1="{px(2)}" y1="{py(2.8)}" x2="{px(26.5)}" y2="{py(2.8)}" stroke="#2a5a8a" stroke-width="7" opacity="0.7"/>')

    # Signal traces
    trace_paths = [
        # Fire-in path
        f'M{px(J1_X+1.5)},{py(J1_Y+1.27)} L{px(D1_X-1)},{py(J1_Y+1.27)} L{px(D1_X-1)},{py(IC_Y-1.27)} L{px(IC_X-3.81)},{py(IC_Y-1.27)}',
        # 555 OUT → Q1 base
        f'M{px(IC_X+1.27)},{py(IC_Y-1.27)} L{px(IC_X+3.5)},{py(IC_Y-1.27)} L{px(R2_X-0.8)},{py(R2_Y)}',
        # Collector → output
        f'M{px(Q1_X)},{py(Q1_Y+2)} L{px(D1_X+1)},{py(Q1_Y+2.5)} L{px(J1_X+1.5)},{py(J1_Y+3.81)}',
        # LED
        f'M{px(Q1_X)},{py(Q1_Y+2)} L{px(LED_X)},{py(LED_Y-0.5)}',
        f'M{px(LED_X)},{py(LED_Y+0.5)} L{px(R3_X-0.8)},{py(R3_Y)} L{px(R3_X+0.8)},{py(R3_Y)} L{px(R3_X)},{py(2.8)}',
        # RV1 to IC
        f'M{px(RV1_X-1.2)},{py(RV1_Y)} L{px(IC_X+3.81)},{py(IC_Y+1.27)}',
        # SW1 to RST
        f'M{px(SW1_X)},{py(SW1_Y+0.8)} L{px(SW1_X)},{py(15.5)}',
        f'M{px(SW1_X+1)},{py(SW1_Y)} L{px(IC_X-3.81)},{py(IC_Y+3.81)}',
    ]
    for p in trace_paths:
        lines.append(f'  <path d="{p}" stroke="#2d8a2d" stroke-width="5" fill="none" opacity="0.8"/>')

    # VCC drops
    for cx,cy in [(IC_X+3.81,IC_Y+3.81),(C2_X,C2_Y+1),(R4_X,R4_Y+1)]:
        lines.append(f'  <line x1="{px(cx)}" y1="{py(cy)}" x2="{px(cx)}" y2="{py(15.5)}" stroke="#c8860a" stroke-width="5" opacity="0.7"/>')
    # GND drops
    for cx,cy in [(IC_X-3.81,IC_Y-3.81),(Q1_X,Q1_Y-2),(C1_X,C1_Y-2)]:
        lines.append(f'  <line x1="{px(cx)}" y1="{py(cy)}" x2="{px(cx)}" y2="{py(2.8)}" stroke="#2a5a8a" stroke-width="5" opacity="0.7"/>')

    def pad(x,y,r=6,hole=2.5):
        return (f'  <circle cx="{px(x)}" cy="{py(y)}" r="{r}" fill="url(#pad)" filter="url(#shadow)"/>'
                f'  <circle cx="{px(x)}" cy="{py(y)}" r="{hole}" fill="#111"/>')

    def smd_pad(x,y,w=8,h=8):
        return f'  <rect x="{px(x)-w/2}" y="{py(y)-h/2}" width="{w}" height="{h}" fill="url(#pad)" rx="1" filter="url(#shadow)"/>'

    # DIP-8 pads
    for i in range(4):
        lines.append(pad(IC_X-3.81, IC_Y-3.81+i*2.54))
        lines.append(pad(IC_X+3.81, IC_Y+3.81-i*2.54))

    # IC body
    lines.append(f'  <rect x="{px(IC_X)-S*4.5}" y="{py(IC_Y+5)}" width="{S*9}" height="{S*10}" rx="3" fill="#1a1a2e" stroke="#c8e8c8" stroke-width="1.5" filter="url(#shadow)"/>')
    lines.append(f'  <circle cx="{px(IC_X-3.5)}" cy="{py(IC_Y+4.5)}" r="4" fill="#4dff4d" opacity="0.7"/>')
    lines.append(f'  <text x="{px(IC_X)}" y="{py(IC_Y)}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="9" font-weight="bold">NE555</text>')
    lines.append(f'  <text x="{px(IC_X)}" y="{py(IC_Y-1.5)}" text-anchor="middle" fill="#888" font-family="monospace" font-size="7">U1</text>')

    # Q1 TO-92
    lines.append(f'  <path d="M{px(Q1_X-1.5)},{py(Q1_Y-2)} A{S*1.5},{S*1.5} 0 0,1 {px(Q1_X+1.5)},{py(Q1_Y-2)} L{px(Q1_X+1.5)},{py(Q1_Y+1)} L{px(Q1_X-1.5)},{py(Q1_Y+1)} Z" fill="#2a2a2a" stroke="#888" stroke-width="1"/>')
    for dx,dy in[(-1.27,-1.5),(0,1.5),(1.27,-1.5)]:
        lines.append(pad(Q1_X+dx,Q1_Y+dy,5,2))
    lines.append(f'  <text x="{px(Q1_X+2)}" y="{py(Q1_Y)}" fill="#c8e8c8" font-family="monospace" font-size="7">Q1</text>')

    # D1 diode
    lines.append(f'  <rect x="{px(D1_X-2)}" y="{py(D1_Y+0.6)}" width="{S*4}" height="{S*1.2}" rx="2" fill="#2a2a2a" stroke="#888" stroke-width="1"/>')
    lines.append(f'  <line x1="{px(D1_X+1.2)}" y1="{py(D1_Y+0.6)}" x2="{px(D1_X+1.2)}" y2="{py(D1_Y-0.6)}" stroke="#c8e8c8" stroke-width="2"/>')
    lines.append(pad(D1_X-2.5,D1_Y,5,2)); lines.append(pad(D1_X+2.5,D1_Y,5,2))
    lines.append(f'  <text x="{px(D1_X)}" y="{py(D1_Y-1.5)}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="7">D1</text>')

    # Resistors
    colors = ["#c0392b","#27ae60","#8e44ad","#2980b9"]
    for (rx,ry),col in zip([(R1_X,R1_Y),(R2_X,R2_Y),(R3_X,R3_Y),(R4_X,R4_Y)],colors):
        lines.append(f'  <rect x="{px(rx-1.5)}" y="{py(ry+0.6)}" width="{S*3}" height="{S*1.2}" rx="2" fill="#8B4513" stroke="#888" stroke-width="1"/>')
        lines.append(f'  <rect x="{px(rx-0.8)}" y="{py(ry+0.6)}" width="4" height="{S*1.2}" fill="{col}" opacity="0.9"/>')
        lines.append(pad(rx-2.5,ry,5,2)); lines.append(pad(rx+2.5,ry,5,2))

    # C1 electrolytic
    lines.append(f'  <rect x="{px(C1_X-1.4)}" y="{py(C1_Y+1.4)}" width="{S*2.8}" height="{S*2.8}" rx="3" fill="#2a4a7a" stroke="#4a7ab0" stroke-width="1.5"/>')
    lines.append(f'  <text x="{px(C1_X)}" y="{py(C1_Y)}" text-anchor="middle" fill="#fff" font-family="monospace" font-size="7">10µ</text>')
    lines.append(f'  <text x="{px(C1_X-0.8)}" y="{py(C1_Y-0.8)}" fill="#fff" font-family="monospace" font-size="8" font-weight="bold">+</text>')
    lines.append(pad(C1_X,C1_Y-1,5,2)); lines.append(pad(C1_X,C1_Y+1,5,2))

    # C2 ceramic
    lines.append(f'  <rect x="{px(C2_X-1.0)}" y="{py(C2_Y+0.8)}" width="{S*2}" height="{S*1.6}" rx="2" fill="#c8a040" stroke="#888" stroke-width="1"/>')
    lines.append(pad(C2_X-1,C2_Y,5,2)); lines.append(pad(C2_X+1,C2_Y,5,2))

    # LED
    lines.append(f'  <circle cx="{px(LED_X)}" cy="{py(LED_Y)}" r="{S*1.2}" fill="#660000" stroke="#aa3333" stroke-width="1.5"/>')
    lines.append(f'  <circle cx="{px(LED_X)}" cy="{py(LED_Y)}" r="{S*0.7}" fill="#cc2222" opacity="0.8"/>')
    lines.append(f'  <circle cx="{px(LED_X-0.4)}" cy="{py(LED_Y+0.5)}" r="{S*0.25}" fill="#ff8888" opacity="0.6"/>')
    lines.append(pad(LED_X,LED_Y-0.5,5,2)); lines.append(pad(LED_X,LED_Y+0.5,5,2))
    lines.append(f'  <text x="{px(LED_X)}" y="{py(LED_Y-2)}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="7">LED1</text>')

    # SW1
    lines.append(f'  <rect x="{px(SW1_X-3)}" y="{py(SW1_Y+1.2)}" width="{S*6}" height="{S*2.4}" rx="3" fill="#1a2a3a" stroke="#4a7ab0" stroke-width="1.5"/>')
    lines.append(f'  <rect x="{px(SW1_X-1.5)}" y="{py(SW1_Y+1)}" width="{S*2}" height="{S*1.6}" rx="2" fill="#4a7ab0"/>')
    lines.append(f'  <text x="{px(SW1_X)}" y="{py(SW1_Y+2.5)}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="7">SW1</text>')
    for dx in[-2,0,2]: lines.append(pad(SW1_X+dx,SW1_Y,5,2))

    # RV1 trimmer
    lines.append(f'  <rect x="{px(RV1_X-2.5)}" y="{py(RV1_Y+2.5)}" width="{S*5}" height="{S*6}" rx="3" fill="#2a1a0a" stroke="#c8860a" stroke-width="1.5"/>')
    lines.append(f'  <circle cx="{px(RV1_X)}" cy="{py(RV1_Y)}" r="{S*1.8}" fill="#1a0a00" stroke="#c8860a" stroke-width="1.5"/>')
    lines.append(f'  <circle cx="{px(RV1_X)}" cy="{py(RV1_Y)}" r="{S*1.0}" fill="#3a2a1a"/>')
    lines.append(f'  <line x1="{px(RV1_X)}" y1="{py(RV1_Y)}" x2="{px(RV1_X)}" y2="{py(RV1_Y+1.5)}" stroke="#ffcc44" stroke-width="3" stroke-linecap="round"/>')
    lines.append(f'  <text x="{px(RV1_X)}" y="{py(RV1_Y-2.8)}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="7">RV1</text>')
    for dx in[-2,0,2]: lines.append(pad(RV1_X+dx,RV1_Y-2.5,5,2))

    # J1 connector
    lines.append(f'  <rect x="{px(J1_X-1.4)}" y="{py(J1_Y+5.5)}" width="{S*2.8}" height="{S*11}" rx="2" fill="#111" stroke="#888" stroke-width="1.5"/>')
    for i in range(9):
        cy = J1_Y - 4*1.27 + i*1.27
        lines.append(pad(J1_X,cy,7,3))
    lines.append(f'  <text x="{px(J1_X+2)}" y="{py(J1_Y+5)}" fill="#c8e8c8" font-family="monospace" font-size="7">J1</text>')

    # Vias
    for vx,vy in[(5.0,9.0),(10.0,8.0),(19.0,16.0)]:
        lines.append(f'  <circle cx="{px(vx)}" cy="{py(vy)}" r="6" fill="url(#via)"/>')
        lines.append(f'  <circle cx="{px(vx)}" cy="{py(vy)}" r="3" fill="#111"/>')

    # Mounting holes
    for mx,my in MH:
        lines.append(f'  <circle cx="{px(mx)}" cy="{py(my)}" r="10" fill="#0e1e0e" stroke="#2a5a2a" stroke-width="2"/>')
        lines.append(f'  <circle cx="{px(mx)}" cy="{py(my)}" r="5" fill="#111" stroke="#555" stroke-width="1"/>')

    # Silkscreen label
    lines.append(f'  <text x="{W/2}" y="{H-4}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="8" opacity="0.6">ATARI AUTOFIRE v1.0 — 28×18mm</text>')

    lines.append('</svg>')
    return "\n".join(lines)


def svg_pcb_bottom():
    """PCB bottom GND plane view"""
    S=20; W,H=BW*S,BH*S
    def px(mm): return mm*S
    def py(mm): return (BH-mm)*S

    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    lines.append(f'  <rect width="{W}" height="{H}" rx="10" fill="#163016"/>')
    # GND copper flood
    lines.append(f'  <rect x="3" y="3" width="{W-6}" height="{H-6}" rx="8" fill="#1e5c1e" opacity="0.9"/>')
    lines.append(f'  <rect width="{W}" height="{H}" rx="10" fill="none" stroke="#2d8a2d" stroke-width="2"/>')
    # hatching to show flood fill
    for x in range(0,int(W),12):
        lines.append(f'  <line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#2a7a2a" stroke-width="0.5" opacity="0.3"/>')
    for y in range(0,int(H),12):
        lines.append(f'  <line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#2a7a2a" stroke-width="0.5" opacity="0.3"/>')
    # pad clearances (circles punched out of GND)
    for i in range(4):
        for cx,cy in[(IC_X-3.81,IC_Y-3.81+i*2.54),(IC_X+3.81,IC_Y+3.81-i*2.54)]:
            lines.append(f'  <circle cx="{px(cx)}" cy="{py(cy)}" r="9" fill="#163016"/>')
            lines.append(f'  <circle cx="{px(cx)}" cy="{py(cy)}" r="6" fill="#c8860a" opacity="0.8"/>')
            lines.append(f'  <circle cx="{px(cx)}" cy="{py(cy)}" r="3" fill="#111"/>')
    # Mounting holes
    for mx,my in MH:
        lines.append(f'  <circle cx="{px(mx)}" cy="{py(my)}" r="10" fill="#0e1e0e" stroke="#2a5a2a" stroke-width="2"/>')
        lines.append(f'  <circle cx="{px(mx)}" cy="{py(my)}" r="5" fill="#111"/>')
    # GND label
    lines.append(f'  <text x="{W/2}" y="{H/2}" text-anchor="middle" fill="#2d8a2d" font-family="monospace" font-size="28" font-weight="bold" opacity="0.15">GND PLANE</text>')
    lines.append(f'  <text x="{W/2}" y="{H-4}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="8" opacity="0.6">ATARI AUTOFIRE v1.0 — BOTTOM COPPER</text>')
    lines.append('</svg>')
    return "\n".join(lines)


def svg_concept():
    """Concept art: joystick cross-section showing PCB installed"""
    W,H=700,420
    lines=[f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0a0e0a"/>
      <stop offset="100%" stop-color="#060a06"/>
    </linearGradient>
    <radialGradient id="joy" cx="50%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#444"/>
      <stop offset="100%" stop-color="#222"/>
    </radialGradient>
    <radialGradient id="glowR" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ff4444" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#ff4444" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowG" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#44ff44" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#44ff44" stop-opacity="0"/>
    </radialGradient>
    <filter id="blur4"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#bg)"/>''']

    # Title
    lines.append(f'  <text x="350" y="36" text-anchor="middle" fill="#4dff4d" font-family="monospace" font-size="20" font-weight="bold" letter-spacing="4">ATARI CX-40 AUTOFIRE MOD</text>')
    lines.append(f'  <text x="350" y="56" text-anchor="middle" fill="#6a8a6a" font-family="monospace" font-size="11" letter-spacing="2">NE555 ASTABLE OSCILLATOR · 4–30 Hz · INTERNAL FIT · 28×18 mm</text>')
    lines.append(f'  <line x1="80" y1="66" x2="620" y2="66" stroke="#1a3a1a" stroke-width="1"/>')

    # Joystick body (cross-section silhouette)
    lines.append(f'  <path d="M140,380 L140,160 Q140,130 170,120 L350,100 L530,120 Q560,130 560,160 L560,380 Z" fill="url(#joy)" stroke="#555" stroke-width="2"/>')
    # Inner shell line
    lines.append(f'  <path d="M155,375 L155,165 Q155,140 178,132 L350,114 L522,132 Q545,140 545,165 L545,375" fill="none" stroke="#3a3a3a" stroke-width="1.5" stroke-dasharray="4 2"/>')

    # PCB board inside joystick
    PCB_X,PCB_Y,PCB_W,PCB_H2 = 220,260,260,52
    lines.append(f'  <rect x="{PCB_X}" y="{PCB_Y}" width="{PCB_W}" height="{PCB_H2}" rx="4" fill="#163016" stroke="#2d8a2d" stroke-width="2" filter="url(#blur2)"/>')
    lines.append(f'  <rect x="{PCB_X}" y="{PCB_Y}" width="{PCB_W}" height="{PCB_H2}" rx="4" fill="#1e4a1e" opacity="0.5"/>')
    # Trace lines on PCB
    for ty in [270,278,286,294,302]:
        lines.append(f'  <line x1="{PCB_X+10}" y1="{ty}" x2="{PCB_X+PCB_W-10}" y2="{ty}" stroke="#2d8a2d" stroke-width="1.5" opacity="0.7"/>')
    # IC block on PCB
    lines.append(f'  <rect x="{PCB_X+20}" y="{PCB_Y+8}" width="40" height="36" rx="2" fill="#1a1a2e" stroke="#c8e8c8" stroke-width="1"/>')
    lines.append(f'  <text x="{PCB_X+40}" y="{PCB_Y+30}" text-anchor="middle" fill="#c8e8c8" font-family="monospace" font-size="7">NE555</text>')
    # Pot on PCB
    lines.append(f'  <circle cx="{PCB_X+PCB_W-40}" cy="{PCB_Y+26}" r="16" fill="#2a1a0a" stroke="#c8860a" stroke-width="1.5"/>')
    lines.append(f'  <circle cx="{PCB_X+PCB_W-40}" cy="{PCB_Y+26}" r="9" fill="#1a0a00"/>')
    lines.append(f'  <line x1="{PCB_X+PCB_W-40}" y1="{PCB_Y+17}" x2="{PCB_X+PCB_W-40}" y2="{PCB_Y+26}" stroke="#ffcc44" stroke-width="2" stroke-linecap="round"/>')
    # LED glow
    lines.append(f'  <circle cx="{PCB_X+PCB_W-15}" cy="{PCB_Y+20}" r="20" fill="url(#glowR)" filter="url(#blur4)"/>')
    lines.append(f'  <circle cx="{PCB_X+PCB_W-15}" cy="{PCB_Y+20}" r="5" fill="#cc2222"/>')
    # SW1
    lines.append(f'  <rect x="{PCB_X+75}" y="{PCB_Y+10}" width="30" height="12" rx="3" fill="#1a2a3a" stroke="#4a7ab0" stroke-width="1"/>')
    lines.append(f'  <rect x="{PCB_X+80}" y="{PCB_Y+11}" width="12" height="10" rx="2" fill="#4a7ab0"/>')

    # PCB label arrow
    lines.append(f'  <line x1="155" y1="286" x2="{PCB_X}" y2="286" stroke="#4dff4d" stroke-width="1" stroke-dasharray="3 2"/>')
    lines.append(f'  <text x="80" y="290" text-anchor="middle" fill="#4dff4d" font-family="monospace" font-size="10">AUTOFIRE PCB</text>')
    lines.append(f'  <text x="80" y="303" text-anchor="middle" fill="#6a8a6a" font-family="monospace" font-size="9">28 × 18 mm</text>')

    # Stick
    lines.append(f'  <rect x="335" y="80" width="30" height="130" rx="8" fill="#333" stroke="#555" stroke-width="1.5"/>')
    lines.append(f'  <ellipse cx="350" cy="82" rx="18" ry="10" fill="#444" stroke="#666" stroke-width="1"/>')

    # Fire button
    lines.append(f'  <circle cx="490" cy="168" r="22" fill="#222" stroke="#555" stroke-width="2"/>')
    lines.append(f'  <circle cx="490" cy="164" r="14" fill="#cc2222" stroke="#ff4444" stroke-width="1.5"/>')
    # Glow
    lines.append(f'  <circle cx="490" cy="164" r="24" fill="url(#glowR)" filter="url(#blur4)" opacity="0.7"/>')

    # DB9 connector at bottom
    lines.append(f'  <rect x="295" y="352" width="110" height="30" rx="3" fill="#111" stroke="#888" stroke-width="1.5"/>')
    lines.append(f'  <text x="350" y="372" text-anchor="middle" fill="#888" font-family="monospace" font-size="10">DE-9 CONNECTOR</text>')
    # Pins
    for i,px2 in enumerate(range(305,400,11)):
        lines.append(f'  <circle cx="{px2}" cy="362" r="3" fill="#c8860a"/>')

    # Cable
    lines.append(f'  <path d="M350,382 Q350,400 350,410" stroke="#555" stroke-width="6" fill="none" stroke-linecap="round"/>')

    # Annotations
    annots = [
        (490, 148, "FIRE BUTTON", "Pin 6 → PCB input"),
        (350, 90,  "JOYSTICK SHAFT", "Passes through freely"),
        (350, 410, "TO ATARI / ST", "DB9 cable"),
    ]
    for ax,ay,title,sub in annots:
        lines.append(f'  <text x="{ax+34}" y="{ay}" fill="#c8e8c8" font-family="monospace" font-size="9" font-weight="bold">{title}</text>')
        lines.append(f'  <text x="{ax+34}" y="{ay+13}" fill="#6a8a6a" font-family="monospace" font-size="8">{sub}</text>')

    # PCB glow overlay
    lines.append(f'  <rect x="{PCB_X}" y="{PCB_Y}" width="{PCB_W}" height="{PCB_H2}" rx="4" fill="url(#glowG)" filter="url(#blur4)" opacity="0.4"/>')

    lines.append('</svg>')
    return "\n".join(lines)


def svg_schematic():
    """Clean schematic SVG"""
    W,H=780,320
    lines=[f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
      <path d="M0,0 L6,3 L0,6 Z" fill="#2d8a2d"/>
    </marker>
  </defs>
  <rect width="{W}" height="{H}" fill="#060e06" rx="6"/>
  <rect width="{W}" height="{H}" rx="6" fill="none" stroke="#1a3a1a" stroke-width="1.5"/>''']

    s = lambda c: f'stroke="{c}" stroke-width="1.5" fill="none"'
    def wire(x1,y1,x2,y2,col="#2d8a2d",w=1.5):
        return f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/>'
    def label(x,y,t,col="#4dff4d",sz=9,anchor="middle"):
        return f'  <text x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}" font-family="monospace" font-size="{sz}">{t}</text>'
    def box(x,y,w,h,fill="#1a1a2e",stroke="#c8e8c8"):
        return f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'

    # Title
    lines.append(label(W//2,22,"ASTABLE 555 AUTOFIRE — SCHEMATIC","#4dff4d",13))
    lines.append(wire(20,30,W-20,30,"#1a3a1a",0.5))

    # Rails
    lines.append(wire(30,50,W-30,50,"#c8860a",2.5))  # VCC
    lines.append(wire(30,280,W-30,280,"#2a5a8a",2.5))  # GND
    lines.append(label(14,54,"+5V","#c8860a",9,"start"))
    lines.append(label(14,284,"GND","#4a6a8a",9,"start"))

    # SW1
    lines.append(wire(80,50,80,80))
    lines.append(box(65,80,30,18,"#1a2a3a","#4a7ab0"))
    lines.append(label(80,93,"SW1","#c8e8c8",8))
    lines.append(wire(80,98,80,115))
    lines.append(label(92,110,"RST","#6a8a6a",8,"start"))

    # 555 IC
    lines.append(box(120,100,90,100,"#1a1a2e","#c8e8c8"))
    lines.append(label(165,148,"NE555","#c8e8c8",11))
    lines.append(label(165,162,"ASTABLE","#6a8a6a",8))
    # pin labels inside
    for py2,pt in[(112,"VCC"),(124,"RST"),(136,"DIS"),(148,"THR"),(160,"TRG"),(172,"OUT"),(184,"CV"),(196,"GND")]:
        lines.append(f'  <text x="124" y="{py2}" fill="#888" font-family="monospace" font-size="7">{pt}</text>')
    # RST wire from SW1
    lines.append(wire(80,115,95,115))
    lines.append(wire(95,115,120,124))
    # VCC to pin8
    lines.append(wire(165,50,165,100))
    # GND from pin1
    lines.append(wire(120,196,100,196))
    lines.append(wire(100,196,100,280))

    # R1
    lines.append(wire(210,50,210,122))
    lines.append(box(202,122,16,10,"#8B4513","#c8860a"))
    lines.append(label(230,130,"R1 1kΩ","#c8e8c8",8,"start"))
    lines.append(wire(210,132,210,136))
    lines.append(wire(120,136,210,136))  # to DIS

    # RV1 trimmer
    lines.append(wire(210,136,210,160))
    lines.append(box(200,160,20,20,"#2a1a0a","#c8860a"))
    lines.append(label(210,175,"⊕","#ffcc44",10))
    lines.append(label(232,172,"RV1 10kΩ","#c8e8c8",8,"start"))
    lines.append(wire(210,180,210,196))
    lines.append(wire(120,148,195,148))  # THR
    lines.append(wire(195,148,195,185))
    lines.append(wire(195,185,210,185))

    # C1
    lines.append(wire(210,196,210,220))
    lines.append(f'  <line x1="200" y1="220" x2="220" y2="220" stroke="#4a7ab0" stroke-width="2.5"/>')
    lines.append(f'  <line x1="200" y1="225" x2="220" y2="225" stroke="#4a7ab0" stroke-width="2.5"/>')
    lines.append(label(232,225,"C1 10µF","#c8e8c8",8,"start"))
    lines.append(wire(210,225,210,280))
    lines.append(wire(120,160,170,160))  # TRG
    lines.append(wire(170,160,170,222))
    lines.append(wire(170,222,200,222))

    # 555 OUT → R2
    lines.append(wire(210,172,270,172))  # OUT
    lines.append(box(270,165,18,14,"#8B4513","#c8860a"))
    lines.append(label(260,160,"R2","#c8e8c8",8))
    lines.append(label(260,200,"10kΩ","#6a8a6a",8))
    lines.append(wire(288,172,320,172))  # to Q1 base

    # Q1 transistor
    lines.append(wire(320,172,330,172))  # base in
    lines.append(f'  <line x1="330" y1="158" x2="330" y2="186" stroke="#c8e8c8" stroke-width="2"/>')  # body line
    lines.append(f'  <line x1="330" y1="162" x2="350" y2="148" stroke="#c8e8c8" stroke-width="1.5"/>') # collector
    lines.append(f'  <line x1="330" y1="182" x2="350" y2="196" stroke="#c8e8c8" stroke-width="1.5"/>') # emitter
    lines.append(f'  <polygon points="346,194 352,196 348,190" fill="#c8860a"/>') # arrow
    lines.append(label(360,164,"Q1","#c8e8c8",8,"start"))
    lines.append(label(360,178,"2N3904","#6a8a6a",8,"start"))
    # emitter to GND
    lines.append(wire(350,196,350,280))
    # collector up
    lines.append(wire(350,148,350,100))

    # R4 pullup
    lines.append(box(342,72,16,14,"#8B4513","#c8860a"))
    lines.append(label(362,83,"R4 10kΩ","#c8e8c8",8,"start"))
    lines.append(wire(350,72,350,50))   # to VCC
    lines.append(wire(350,86,350,100))

    # D1 + fire output
    lines.append(wire(350,100,420,100))
    lines.append(box(420,92,20,16,"#2a2a2a","#888"))
    lines.append(f'  <polygon points="422,94 422,106 432,100" fill="#c8860a"/>') # diode symbol
    lines.append(f'  <line x1="432" y1="94" x2="432" y2="106" stroke="#c8e8c8" stroke-width="2"/>')
    lines.append(label(430,88,"D1","#c8e8c8",8))
    lines.append(wire(440,100,500,100))
    lines.append(label(500,97,"→ FIRE OUT","#4dff4d",9,"start"))
    lines.append(label(500,109,"(DB9 Pin 6)","#6a8a6a",8,"start"))

    # LED branch
    lines.append(wire(350,100,350,70))
    lines.append(wire(350,70,580,70))
    # R3
    lines.append(box(570,62,18,16,"#8B4513","#c8860a"))
    lines.append(label(560,58,"R3 470Ω","#c8e8c8",8))
    lines.append(wire(588,70,620,70))
    # LED
    lines.append(f'  <circle cx="634" cy="70" r="12" fill="#3a1010" stroke="#cc2222" stroke-width="1.5"/>')
    lines.append(f'  <circle cx="634" cy="70" r="6" fill="#cc2222" opacity="0.8"/>')
    lines.append(label(634,58,"LED1","#c8e8c8",8))
    lines.append(wire(634,82,634,280))  # LED to GND

    # C2 bypass
    lines.append(wire(480,50,480,62))
    lines.append(f'  <line x1="470" y1="62" x2="490" y2="62" stroke="#4a7ab0" stroke-width="2.5"/>')
    lines.append(f'  <line x1="470" y1="67" x2="490" y2="67" stroke="#4a7ab0" stroke-width="2.5"/>')
    lines.append(label(496,65,"C2 100nF","#c8e8c8",8,"start"))
    lines.append(wire(480,67,480,280))

    # Fire in label
    lines.append(label(36,100,"← FIRE IN","#4dff4d",9,"start"))
    lines.append(label(36,112,"(DB9 Pin 6)","#6a8a6a",8,"start"))
    lines.append(wire(95,106,120,106))

    # Border
    lines.append(f'  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="5" fill="none" stroke="#1a3a1a" stroke-width="0.5" stroke-dasharray="4 2"/>')

    lines.append('</svg>')
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════
# WRITE ALL GERBERS
# ═══════════════════════════════════════════════════════════════════
gerber_files = {
    "AtariAutofire-F_Cu.gbr":      gen_fcu(),
    "AtariAutofire-B_Cu.gbr":      gen_bcu(),
    "AtariAutofire-F_Mask.gbr":    gen_fmask(),
    "AtariAutofire-B_Mask.gbr":    gen_bmask(),
    "AtariAutofire-F_SilkS.gbr":   gen_fsilk(),
    "AtariAutofire-B_SilkS.gbr":   gen_empty("Legend,Bot"),
    "AtariAutofire-F_Paste.gbr":   gen_empty("SolderPaste,Top"),
    "AtariAutofire-B_Paste.gbr":   gen_empty("SolderPaste,Bot"),
    "AtariAutofire-Edge_Cuts.gbr": gen_edge(),
    "AtariAutofire-PTH.drl":       gen_drill(),
}
for name, content in gerber_files.items():
    with open(f"{GERB}/{name}", "w") as fh: fh.write(content)
    print(f"  gerber  {name}")

# ZIP the gerbers
zip_path = f"{ROOT}/hardware/AtariAutofire-Gerbers.zip"
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as zf:
    for name in gerber_files:
        zf.write(f"{GERB}/{name}", name)
print(f"  zip     AtariAutofire-Gerbers.zip")

# ═══════════════════════════════════════════════════════════════════
# WRITE SVG IMAGES
# ═══════════════════════════════════════════════════════════════════
imgs_out = {
    "pcb_top.svg":     svg_pcb_top(),
    "pcb_bottom.svg":  svg_pcb_bottom(),
    "concept.svg":     svg_concept(),
    "schematic.svg":   svg_schematic(),
}
for name, content in imgs_out.items():
    with open(f"{IMGS}/{name}", "w") as fh: fh.write(content)
    print(f"  image   {name}")

# ═══════════════════════════════════════════════════════════════════
# BOM CSV
# ═══════════════════════════════════════════════════════════════════
bom = """Ref,Value,Footprint,Description,Qty,Mouser / LCSC Example
U1,NE555P,DIP-8,Timer IC — CMOS LMC555 preferred for lower power,1,595-NE555P
Q1,2N3904,TO-92,NPN switching transistor,1,512-2N3904
D1,1N4148,DO-35,Signal / clamp diode,1,512-1N4148
RV1,10kΩ trimmer,Bourns 3296W / 3296X,Speed pot — horizontal,1,652-3296W-1-103LF
R1,1kΩ,Axial 5mm,Timing resistor,1,—
R2,10kΩ,Axial 5mm,Base resistor Q1,1,—
R3,470Ω,Axial 5mm,LED current limiter,1,—
R4,10kΩ,Axial 5mm,Pull-up on fire output,1,—
C1,10µF 16V,Electrolytic Ø5mm h=11,Timing capacitor — polarised,1,—
C2,100nF,Ceramic 2mm pitch,VCC bypass,1,—
SW1,SPDT slide,SS12D00G3 (2mm pitch),Enable switch,1,CUI SS-12D00-G3
LED1,3mm Red,Through-hole,Fire indicator (optional),1,—
J1,9-pin SIL,2.54mm pitch,Joystick connector header,1,—
"""
with open(f"{ROOT}/hardware/BOM.csv","w") as fh: fh.write(bom)
print(f"  bom     BOM.csv")

# ═══════════════════════════════════════════════════════════════════
# generate_gerbers.py source (so it's in the repo)
# ═══════════════════════════════════════════════════════════════════
import shutil
shutil.copy("/home/claude/gen_all.py", f"{SRC}/generate_gerbers.py")
print(f"  src     generate_gerbers.py")

# ═══════════════════════════════════════════════════════════════════
# .gitignore
# ═══════════════════════════════════════════════════════════════════
gitignore = """# Python
__pycache__/
*.pyc
*.pyo
.venv/

# OS
.DS_Store
Thumbs.db

# KiCad backups (if you import into KiCad later)
*.bak
*.kicad_pcb-bak
fp-info-cache
"""
with open(f"{ROOT}/.gitignore","w") as fh: fh.write(gitignore)

# ═══════════════════════════════════════════════════════════════════
# LICENSE
# ═══════════════════════════════════════════════════════════════════
lic = f"""CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)

Copyright (C) {datetime.now(timezone.utc).year} — Open Hardware

This source describes Open Hardware and is licensed under the CERN-OHL-P v2.

You may redistribute and modify this source and make products using it under
the terms of the CERN-OHL-P v2 (https://ohwr.org/cern_ohl_p_v2.txt).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING
OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE.
Please see the CERN-OHL-P v2 for applicable conditions.
"""
with open(f"{ROOT}/LICENSE","w") as fh: fh.write(lic)

print("\n  All files written.")
