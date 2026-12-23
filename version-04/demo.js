const labels={
 close:'Last premium',is_call:'Call or put',log_moneyness:'Spot versus strike',abs_moneyness:'Distance from strike',
 dte_days:'Days to expiry',is_expiry_day:'Expiry session',min_from_open:'Minutes since open',iv:'Implied volatility',
 delta:'Spot sensitivity',gamma:'Delta sensitivity',theta:'Daily time decay',vega:'Volatility sensitivity',
 atm_iv:'At-the-money IV',atm_straddle:'ATM straddle price',implied_move_pct:'Implied move',pcr_oi:'Put / call open interest',
 skew:'Put versus call IV',spot_range_15m:'15-min index range',spot_mean_dist:'Distance from index mean',
 oi_chg_15m:'15-min open interest change',rel_vol_20m:'Relative volume',past_range:'Prior 30-min range',past_rv:'Prior realized volatility'
};
function label(k){
 const parts=k.split('_');
 return labels[k]||parts.at(-1)+' '+({spot_ret:'index return',spot_rvol:'index volatility',opt_ret:'premium return',iv_chg:'IV change'})[parts.slice(0,-1).join('_')];
}
let actual=null,marks,selected,requestId=0;
function summary(r){
 actual=null;
 $('outcome').hidden=true;
 $('reveal').disabled=false;
 $('replayControls').hidden=!r.radius;
 $('strike').parentElement.hidden=!!r.radius;
 set('headline', r.regime_signal==='NO_TRADE'?'SKIP · No qualified setup':r.regime_signal);
 set('costHint','Estimated round trip '+rs(r.cost)+'/unit at unchanged price');
 set('validation',num(report.test.coverage)+'% range coverage · 80% target');
 set('sampleSize','CatBoost · '+report.sessions+' sessions · '+report.test.sessions+' held out per replay series');
 set('context',num(r.strike,0)+' '+r.option_type+'   ·   NIFTY '+num(r.spot_close)+'   ·   '+$('money').textContent+'   ·   IV '+pct(r.iv)+'   ·   Δ '+num(r.delta,3)+'   ·   Θ '+num(r.theta));
 $('drivers').innerHTML=r.drivers.map(([k,v])=>'<div class="end line" title="'+k+'"><span>'+label(k)+'</span><b style="color:'+(v>0?'var(--sea)':'var(--red)')+'">'+(v>0?'+':'−')+rs(Math.abs(v))+'</b></div>').join('');
}
async function jump(i){
 const id=++requestId;
 $('message').hidden=false;set('message','Scoring historical prefix…');
 try{
 const response=await fetch('/playback/'+i);
 if(!response.ok)throw Error('Replay unavailable. Rebuild with python run_v4.py.');
 const r=await response.json();if(id!==requestId)return;
 selected=i;$('slider').value=i;source='Illustrative replay · '+(i+1)+' of '+marks.times.length;
 rows=[r];$('reset').hidden=false;set('source','Historical replay');page(false);show(r);$('message').hidden=true;
 }catch(e){set('message',e.message)}
}
async function bookmarks(){
 marks=await (await fetch('/playback')).json();
 $('slider').max=marks.times.length-1;
 for(let k of ['opening','midday','strongest'])$(k).onclick=()=>jump(marks[k]);
 $('slider').onchange=e=>jump(+e.target.value);
}
$('reveal').onclick=async()=>{
 if(actual){actual=null;$('outcome').hidden=true;set('reveal','Reveal actual');draw();return}
 const r=current;
 const data=await (await fetch('/playback/'+selected+'?reveal=true')).json();
 if(current!==r)return;
 actual=data;
 set('reveal','Hide actual');
 $('outcome').hidden=false;
 set('outcome',(Math.abs(data.exit-r.market_px)<=r.radius?'Close inside band ✓':'Close outside band')+
 ' · 15-min valuation error '+rs(Math.abs(data.price-r.fair_px_15m))+' · Realized range '+rs(data.realized)+
 (data.realized>=r.lower&&data.realized<=r.upper?' (inside)':' (outside)')+' · 30-min move '+rs(data.move)+' · '+r.regime_signal.replaceAll('_',' '));
 draw();
};
function draw(hover){
 if(!current||$('explore').hidden)return;
 const c=$('plot'),g=c.getContext('2d'),s=devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;
 c.width=w*s;c.height=h*s;g.scale(s,s);
 const r=current,past=r.candles.slice(-60),bars=past.concat(actual?.candles||[]),n=past.length,count=n+(r.radius?31:0),
 dx=(w-52)/count,x=i=>(i+.5)*dx,high=Math.max(...bars.map(b=>b[1]),r.market_px+(r.radius||0)),low=Math.max(0,Math.min(...bars.map(b=>b[2]),r.market_px-(r.radius||0))),
 bottom=h-68,y=v=>12+(high-v)*(bottom-16)/(high-low||1),maxVol=Math.max(...bars.map(b=>b[4]),1);
 g.font='11px Segoe UI';g.fillStyle='#657187';
 for(let i=0;i<=4;i++){let v=low+i*(high-low)/4;g.fillText(num(v,1),w-47,y(v)+4);g.fillStyle='#edf0f6';g.fillRect(0,y(v),w-52,1);g.fillStyle='#657187'}
 if(r.radius){
 g.beginPath();for(let i=0;i<=31;i++)g.lineTo(x(n-1+i),y(r.market_px+r.radius*Math.sqrt(i/31)));
 for(let i=31;i>=0;i--)g.lineTo(x(n-1+i),y(Math.max(0,r.market_px-r.radius*Math.sqrt(i/31))));
 g.fillStyle='#8966ef38';g.fill();g.strokeStyle='#9670dd';g.stroke();
 g.fillStyle='#7653ca';g.fillRect(x(n-1),3,1,h-25);g.fillText('+31m',w-82,h-4);
 }
 bars.forEach(([o,hi,lo,v,vol],i)=>{
 g.fillStyle=v>=o?'#008778':'#d14e60';g.fillRect(x(i),y(hi),1,Math.max(1,y(lo)-y(hi)));
 g.fillRect(x(i)-dx*.34,y(Math.max(o,v)),dx*.72,Math.max(1,Math.abs(y(o)-y(v))));
 g.globalAlpha=.4;g.fillRect(x(i)-dx*.34,h-24,dx*.72,-vol/maxVol*34);g.globalAlpha=1;
 });
 g.fillStyle='#66778d';g.fillText(r.history.at(-n)[0],0,h-4);g.fillText(r.timestamp.slice(-5),x(n-1)-24,h-4);g.fillText('Vol',w-44,h-31);
 const i=Math.floor(hover/dx),b=bars[i];$('tooltip').hidden=!b;
 if(b){set('tooltip',(i<n?r.history.at(i-n)[0]:'+'+(i-n+1)+'m')+' · '+rs(b[3])+' · Vol '+num(b[4],0));$('tooltip').style.left=Math.min(w-215,Math.max(0,hover-90))+'px'}
}
async function backtest(net){
 const data=await (await fetch('/costs')).json();
 $('costResult').innerHTML=table('One-lot replay · 121 priced windows',['Policy','Trades','Win rate','Cost / unit','P&L / unit','Profit factor'],Object.entries(data).map(([k,v])=>{
 const p=v[net?'net':'gross'];return [k,p.trades,p.trades?num(p.win_rate)+'%':'—',p.trades?rs(p.cost_per_unit):'—',rs(p.net_per_unit),num(p.profit_factor)]
 }),net?'Includes 0.15% sell STT, brokerage, fees and assumed slippage. One missing window excluded.':'All trading costs removed for comparison. One missing window excluded.');
 $('gross').classList.toggle('active',!net);$('net').classList.toggle('active',net);
}
$('gross').onclick=()=>backtest(false);$('net').onclick=()=>backtest(true);
$('backBtn').onclick=()=>{page(true);$('audit').hidden=true;$('back').hidden=false;$('auditBtn').classList.remove('active');$('backBtn').classList.add('active');backtest(true)};
bookmarks();
