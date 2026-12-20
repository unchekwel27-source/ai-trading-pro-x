from flask import Flask, jsonify, render_template_string, request
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timezone

app = Flask(__name__)

PAGE = r"""
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b1220">
<title>AI TRADING PRO X</title>
<script src="https://unpkg.com/lightweight-charts@4.2.2/dist/lightweight-charts.standalone.production.js"></script>
<style>
:root{--bg:#0b1220;--panel:#121d30;--line:#26354c;--muted:#9aabc2;--txt:#eef4ff;--green:#25c58a;--red:#ff6577;--blue:#64a8ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:14px system-ui,-apple-system,Segoe UI,sans-serif}
.wrap{max-width:1050px;margin:auto;padding:14px}.top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:14px}
h1{font-size:19px;margin:0;letter-spacing:.5px}.sub{color:var(--muted);font-size:12px;margin-top:3px}
.pill{border:1px solid #27634f;color:#78e2b6;background:#123326;border-radius:30px;padding:6px 10px;font-size:11px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:13px;margin-bottom:12px}
.controls{display:grid;grid-template-columns:1fr 1fr auto;gap:8px}
select,button{background:#1b2a40;color:var(--txt);border:1px solid #344761;border-radius:9px;padding:11px;font-size:14px;min-width:0}
button{background:#2365b5;border:0;font-weight:650;cursor:pointer}
.price{font-size:27px;font-weight:750;margin:8px 0 2px}.muted{color:var(--muted)}.small{font-size:11px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.metric{background:#0d1728;border:1px solid var(--line);padding:10px;border-radius:10px;min-width:0}
.metric b{display:block;font-size:16px;margin-top:5px;overflow-wrap:anywhere}.metric span{font-size:11px;color:var(--muted)}
.signal{display:flex;align-items:center;justify-content:space-between;gap:10px}.signal strong{font-size:20px}.bull{color:var(--green)}.bear{color:var(--red)}.neutral{color:#f2c66d}
#chart{height:340px;width:100%}.tf{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}.tf button{padding:7px 10px;font-size:12px;background:#1a2940}.tf button.active{background:#2365b5}
.note{font-size:11px;color:var(--muted);line-height:1.5}.footer{text-align:center;color:#74859d;font-size:11px;padding:8px}
@media(max-width:620px){.wrap{padding:10px}.grid{grid-template-columns:repeat(2,1fr)}.controls{grid-template-columns:1fr 1fr}.controls button{grid-column:1/-1}.price{font-size:24px}#chart{height:300px}.top h1{font-size:17px}}
</style></head>
<body><main class="wrap">
<div class="top"><div><h1>AI TRADING PRO X</h1><div class="sub">Market dashboard · data publik · analisis edukasi</div></div><span class="pill">● DATA MODE</span></div>
<section class="panel">
 <div class="controls">
  <select id="asset"><option value="GC=F">GOLD · Gold Futures</option><option value="NQ=F">US100 · Nasdaq 100 Futures</option></select>
  <select id="period"><option value="1m">M1</option><option value="5m" selected>M5</option><option value="15m">M15</option><option value="30m">M30</option><option value="1h">H1</option><option value="4h">H4</option></select>
  <button id="refresh">Muat ulang</button>
 </div>
 <div class="price" id="price">Memuat data…</div><div class="muted small" id="change">Menunggu data pasar</div>
</section>
<section class="panel">
 <div class="signal"><div><div class="muted small">RINGKASAN INDIKATOR</div><strong id="signal" class="neutral">MENGANALISIS</strong></div><div class="muted small" id="updated">—</div></div>
 <div class="note" id="reason" style="margin-top:8px">Mengambil candle publik…</div>
</section>
<section class="panel"><div class="muted small">GRAFIK CANDLESTICK</div><div id="chart"></div><div class="note">Grafik memakai data publik Yahoo Finance. Feed dapat terlambat, dibatasi, atau tidak tersedia pada jam tertentu.</div></section>
<section class="panel"><div class="muted small" style="margin-bottom:9px">INDIKATOR TEKNIKAL</div>
 <div class="grid">
  <div class="metric"><span>EMA 9</span><b id="ema9">—</b></div><div class="metric"><span>EMA 21</span><b id="ema21">—</b></div>
  <div class="metric"><span>EMA 50</span><b id="ema50">—</b></div><div class="metric"><span>RSI 14</span><b id="rsi">—</b></div>
  <div class="metric"><span>ATR 14</span><b id="atr">—</b></div><div class="metric"><span>MACD</span><b id="macd">—</b></div>
  <div class="metric"><span>Volume</span><b id="volume">—</b></div><div class="metric"><span>Jumlah candle</span><b id="bars">—</b></div>
 </div>
</section>
<section class="panel note"><b>Catatan penting</b><br>Ini alat pemantauan dan pembelajaran, bukan penasihat keuangan atau jaminan hasil. Label bullish/bearish hanya merangkum indikator historis; bukan perintah untuk membuka posisi. Jangan gunakan sebagai dasar transaksi uang sungguhan. Tidak ada eksekusi order atau koneksi akun broker.</section>
<div class="footer">AI TRADING PRO X · Refresh manual · Tidak menjamin akurasi sinyal</div>
</main>
<script>
let chart, candleSeries;
function initChart(){
 const el=document.getElementById('chart');
 chart=LightweightCharts.createChart(el,{width:el.clientWidth,height:el.clientHeight,layout:{background:{color:'#121d30'},textColor:'#a9b9cf'},grid:{vertLines:{color:'#1d2b40'},horzLines:{color:'#1d2b40'}},rightPriceScale:{borderColor:'#33445b'},timeScale:{borderColor:'#33445b',timeVisible:true,secondsVisible:false}});
 candleSeries=chart.addCandlestickSeries({upColor:'#25c58a',downColor:'#ff6577',borderUpColor:'#25c58a',borderDownColor:'#ff6577',wickUpColor:'#25c58a',wickDownColor:'#ff6577'});
 new ResizeObserver(()=>chart.applyOptions({width:el.clientWidth})).observe(el);
}
function fmt(v){return Number.isFinite(v)?v.toLocaleString('en-US',{maximumFractionDigits:2}):'—'}
async function load(){
 const asset=document.getElementById('asset').value, tf=document.getElementById('period').value;
 document.getElementById('signal').textContent='MENGANALISIS';
 document.getElementById('reason').textContent='Mengambil data candle publik…';
 try{
  const res=await fetch(`/api/market?symbol=${encodeURIComponent(asset)}&interval=${tf}`);
  const d=await res.json(); if(!res.ok) throw new Error(d.error||'Data tidak tersedia');
  candleSeries.setData(d.candles);
  chart.timeScale().fitContent();
  document.getElementById('price').textContent=fmt(d.last);
  document.getElementById('change').textContent=`${d.name} · perubahan candle terakhir ${d.change>=0?'+':''}${fmt(d.change)} (${fmt(d.change_pct)}%)`;
  const s=document.getElementById('signal');s.textContent=d.signal;s.className=d.signal==='BULLISH'?'bull':d.signal==='BEARISH'?'bear':'neutral';
  document.getElementById('reason').textContent=d.reason;
  document.getElementById('updated').textContent='Update: '+new Date().toLocaleTimeString('id-ID');
  for(const [id,key] of [['ema9','ema9'],['ema21','ema21'],['ema50','ema50'],['rsi','rsi'],['atr','atr'],['macd','macd'],['volume','volume'],['bars','bars']])document.getElementById(id).textContent=fmt(d[key]);
 }catch(e){document.getElementById('signal').textContent='DATA TIDAK TERSEDIA';document.getElementById('signal').className='neutral';document.getElementById('reason').textContent=e.message+'. Coba timeframe lain atau muat ulang.';document.getElementById('price').textContent='—';}
}
document.getElementById('refresh').addEventListener('click',load);
document.getElementById('asset').addEventListener('change',load);
document.getElementById('period').addEventListener('change',load);
initChart();load();
</script></body></html>
"""

PERIODS = {
    "1m": ("1m", "1d"), "5m": ("5m", "5d"), "15m": ("15m", "1mo"),
    "30m": ("30m", "1mo"), "1h": ("60m", "3mo"), "4h": ("60m", "3mo")
}
NAMES = {"GC=F": "GOLD · Gold Futures", "NQ=F": "US100 · Nasdaq 100 Futures"}

def rsi(series, n=14):
    delta = series.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/n, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def make_payload(symbol, interval):
    if symbol not in NAMES: raise ValueError("Simbol tidak didukung")
    if interval not in PERIODS: raise ValueError("Timeframe tidak didukung")
    yf_interval, period = PERIODS[interval]
    df = yf.Ticker(symbol).history(period=period, interval=yf_interval, auto_adjust=False)
    if df is None or df.empty: raise ValueError("Sumber publik tidak mengirim candle untuk pilihan ini")
    df = df.dropna(subset=["Open","High","Low","Close"]).copy()
    if interval == "4h":
        df = df.resample("4h").agg({"Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"}).dropna()
    c = df["Close"]
    df["ema9"] = c.ewm(span=9, adjust=False).mean()
    df["ema21"] = c.ewm(span=21, adjust=False).mean()
    df["ema50"] = c.ewm(span=50, adjust=False).mean()
    df["rsi"] = rsi(c)
    prev = c.shift(1)
    tr = pd.concat([(df["High"]-df["Low"]), (df["High"]-prev).abs(), (df["Low"]-prev).abs()], axis=1).max(axis=1)
    df["atr"] = tr.rolling(14).mean()
    macd_line = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    df["macd_hist"] = macd_line - signal_line
    last = df.iloc[-1]
    if len(df) < 55: raise ValueError("Candle belum cukup untuk menghitung indikator. Coba timeframe lebih besar.")
    votes = []
    votes.append(1 if last.ema9 > last.ema21 else -1)
    votes.append(1 if last.ema21 > last.ema50 else -1)
    votes.append(1 if last.macd_hist > 0 else -1)
    votes.append(1 if 50 < last.rsi < 70 else (-1 if 30 < last.rsi < 50 else 0))
    score = sum(votes)
    signal = "BULLISH" if score >= 3 else ("BEARISH" if score <= -3 else "NETRAL")
    reason = f"Skor indikator {score:+d}/4. EMA, RSI, dan MACD memberi ringkasan arah; konfirmasi tambahan tetap diperlukan."
    candles = []
    for idx, row in df.tail(250).iterrows():
        t = int(idx.timestamp())
        candles.append({"time":t,"open":round(float(row.Open),6),"high":round(float(row.High),6),"low":round(float(row.Low),6),"close":round(float(row.Close),6)})
    prevclose = float(df.Close.iloc[-2]) if len(df)>1 else float(last.Close)
    return {
        "name": NAMES[symbol], "last": float(last.Close),
        "change": float(last.Close-prevclose),
        "change_pct": float((last.Close/prevclose-1)*100) if prevclose else 0,
        "ema9": float(last.ema9), "ema21": float(last.ema21), "ema50": float(last.ema50),
        "rsi": float(last.rsi), "atr": float(last.atr), "macd": float(last.macd_hist),
        "volume": float(last.Volume) if pd.notna(last.Volume) else 0,
        "bars": int(len(df)), "signal": signal, "reason": reason, "candles": candles
    }

@app.get("/")
def home(): return render_template_string(PAGE)

@app.get("/api/market")
def market():
    try:
        symbol=request.args.get("symbol","GC=F")
        interval=request.args.get("interval","5m")
        return jsonify(make_payload(symbol,interval))
    except Exception as e:
        return jsonify({"error":str(e)}), 503

@app.get("/health")
def health(): return jsonify({"status":"ok","time":datetime.now(timezone.utc).isoformat()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
