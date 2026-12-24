{
const LIVE=!/claude/.test(location.hostname),ROOT=document.body.dataset.root,START=document.body.dataset.place;
const $=i=>document.getElementById(i),INK='#43243f';
// 区域コード:[街の名前,列,行,幅,高さ,地図での名前]（半マス単位、1始まり）。列なしは地図の外
const P={'016010':['札幌',22,1,5,4,'北海道'],'020010':['青森',23,6,4,2,'青森'],'030010':['盛岡',25,8,2,2,'岩手'],'040010':['仙台',25,10,2,2,'宮城'],'050010':['秋田',23,8,2,2,'秋田'],'060010':['山形',23,10,2,2,'山形'],'070010':['福島',23,12,4,2,'福島'],'080010':['水戸',25,14,2,2,'茨城'],'090010':['宇都宮',23,14,2,2,'栃木'],'100010':['前橋',21,14,2,2,'群馬'],'110010':['さいたま',23,16,2,2,'埼玉'],'120010':['千葉',25,16,2,4,'千葉'],'130010':['東京',23,18,2,2,'東京'],'140010':['横浜',23,20,2,2,'神奈川'],'150010':['新潟',19,12,4,2,'新潟'],'160010':['富山',17,13,2,2,'富山'],'170010':['金沢',15,13,2,2,'石川'],'180010':['福井',15,15,2,2,'福井'],'190010':['甲府',21,16,2,3,'山梨'],'200010':['長野',19,14,2,5,'長野'],'210010':['岐阜',17,15,2,4,'岐阜'],'220010':['静岡',19,19,4,2,'静岡'],'230010':['名古屋',17,19,2,2,'愛知'],'240010':['津',15,21,2,2,'三重'],'250010':['大津',15,17,2,2,'滋賀'],'260010':['京都',13,17,2,2,'京都'],'270000':['大阪',13,19,2,2,'大阪'],'280010':['神戸',11,17,2,4,'兵庫'],'290010':['奈良',15,19,2,2,'奈良'],'300010':['和歌山',13,21,2,2,'和歌山'],'310010':['鳥取',9,17,2,2,'鳥取'],'320010':['松江',7,17,2,2,'島根'],'330010':['岡山',9,19,2,2,'岡山'],'340010':['広島',7,19,2,2,'広島'],'350020':['山口',5,19,2,2,'山口'],'360010':['徳島',10,24,2,2,'徳島'],'370000':['高松',10,22,2,2,'香川'],'380010':['松山',8,22,2,2,'愛媛'],'390010':['高知',8,24,2,2,'高知'],'400010':['福岡',3,22,2,2,'福岡'],'410010':['佐賀',1,22,2,2,'佐賀'],'420010':['長崎',1,24,2,2,'長崎'],'430010':['熊本',3,24,2,2,'熊本'],'440010':['大分',5,22,2,2,'大分'],'450010':['宮崎',5,24,2,3,'宮崎'],'460010':['鹿児島',3,26,2,2,'鹿児島'],'471010':['那覇',1,29,2,2,'沖縄'],
'012010':['旭川'],'014020':['釧路'],'014030':['帯広'],'017010':['函館'],'070030':['会津若松'],'110030':['秩父'],'210020':['高山'],'200020':['松本'],'220040':['浜松'],'400020':['北九州']};
// プルダウンの並び（北から順）
const ORD='016010 020010 030010 040010 050010 060010 070010 080010 090010 100010 110010 120010 130010 140010 150010 160010 170010 180010 190010 200010 210010 220010 230010 240010 250010 260010 270000 280010 290010 300010 310010 320010 330010 340010 350020 360010 370000 380010 390010 400010 410010 420010 430010 440010 450010 460010 471010'.split(' ');
const ORDX='012010 014020 014030 017010 070030 110030 210020 200020 220040 400020'.split(' ');
const L=n=>n<1?0:n<3?1:n<7?2:n<14?3:4;
const eye=(x,y,s,c)=>`<circle cx="${x}" cy="${y}" r="${s}" fill="${c}"/>`;
// 気分の顔：0にっこり 1ふつう 2うーん 3ひえー 4ぐるぐる
function face(l,c,cheek='#ff8fb1'){const st=`fill="none" stroke="${c}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"`;
 const e=[`<path d="M8 13q5-8 10 0M42 13q5-8 10 0" ${st}/>`,eye(14,11,4,c)+eye(46,11,4,c),eye(14,12,4,c)+eye(46,12,4,c),`<path d="M9 6l9 5-9 5M51 6l-9 5 9 5" ${st}/>`,`<path d="M9 6l9 10M18 6l-9 10M42 6l9 10M51 6l-9 10" ${st}/>`][l];
 const m=[`<path d="M23 16q7 11 14 0" ${st}/>`,`<path d="M24 18q6 6 12 0" ${st}/>`,`<path d="M25 21h10" ${st}/>`,`<path d="M21 22q4.5-6 9 0t9 0" ${st}/>`,`<ellipse cx="30" cy="21" rx="6" ry="6" fill="${c}"/>`][l];
 return `<ellipse cx="5" cy="20" rx="5" ry="3.4" fill="${cheek}"/><ellipse cx="55" cy="20" rx="5" ry="3.4" fill="${cheek}"/>`+e+m}
const fsvg=(l)=>`<svg viewBox="-1 0 62 30" aria-hidden="true">${face(l,l>3?'#fff':INK)}</svg>`;
const md=s=>{const a=s.split('-');return +a[1]+'/'+ +a[2]},ymd=s=>{const a=s.split('-');return +a[0]+'/'+ +a[1]+'/'+ +a[2]};
const gap=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/864e5);
let D,cur;

function prep(s){ // 連続日数と順位を出す
 s.label=P[s.id][0];s.map=P[s.id][5]||s.label;s.n=s.cur?gap(s.cur,D.today)+1:0;s.wet=gap(s.last,D.today);
 let up=0;for(const k in s.h)if(+k>s.n)up+=s.h[k];s.rank=up+1;s.tie=!!s.h[s.n];s.max=s.top[0]}
function tile(s){const p=P[s.id],w=s.map.length>2&&!(p[3]>2)?' class="w"':'';
 return `<button class="t l${L(s.n)}${p[3]>4?' hk':''}" data-id="${s.id}" ${p[1]?`style="grid-area:${p[2]}/${p[1]}/span ${p[4]}/span ${p[3]}"`:''} aria-label="${s.label} ${s.n}日連続"><i${w}>${s.map}</i>${fsvg(L(s.n))}<b>${s.n}</b></button>`}
const row=(k,w,t,c='')=>`<li class="${c}"><span class="pop">${k}</span><div class="b" style="--w:${Math.max(3,w)}%"><span>${t}</span></div></li>`;

// ラクダの頭。l=乾きぐあい
const SK=['#d98d4b','#dc9552','#dc9c5c','#d3a068','#c7a47a'];
function head(l){const st=`stroke="${INK}" stroke-width="6" stroke-linejoin="round"`,ln=`fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"`,sk=SK[l],dr=l>2?14:0;
 const ear=s=>`<g transform="scale(${s} 1) translate(43 -36) rotate(${36+dr*3})"><ellipse cy="-13" rx="13" ry="21" fill="${sk}" ${st}/><ellipse cy="-12" rx="5" ry="11" fill="#ffc9b0"/></g>`;
 const eyes=face(l,INK).replace(/<path d="M2[1-5][^>]*>|<ellipse cx="30"[^>]*>/,'');
 const lash=l===1||l===2?`<path d="M-26-15l-7-1M26-15l7-1" ${ln}/>`:'';
 const mouth=[`<path d="M-17 35Q-8 46 0 36Q8 46 17 35" ${ln}/>`,`<path d="M-15 37Q-7 44 0 37Q7 44 15 37" ${ln}/>`,`<path d="M-13 40h26" ${ln}/>`,`<path d="M2 42q12 2 11 14q-1 9-9 8q-8-1-6-20z" fill="#ff7d8e" stroke="${INK}" stroke-width="4"/><path d="M-16 41q8-6 16 0t16 0" ${ln}/>`,`<ellipse cy="42" rx="14" ry="10" fill="${INK}"/><path d="M0 40q14 2 12 20q-2 10-11 9q-9-2-7-26z" fill="#ff7d8e" stroke="${INK}" stroke-width="4"/>`][l];
 return `${ear(1)}${ear(-1)}<path d="M-50-14Q-50-60 0-60Q50-60 50-14Q50 26 0 26Q-50 26-50-14z" fill="${sk}" ${st}/>
 <path d="M-27-48Q-34-70-15-68Q-12-84 2-76Q18-84 18-67Q35-68 27-47Q14-56 8-45Q-2-58-9-45Q-16-56-27-48z" fill="#8a4b2a" ${st}/>
 <path d="M-46 24Q-46-4 0-4Q46-4 46 24Q46 58 0 58Q-46 58-46 24z" fill="#f7d0a0" ${st}/>${mouth}<path d="M-15 12l6 6M15 12l-6 6" ${ln}/>
 <g transform="translate(-33 -31) scale(1.1)">${eyes}</g>${lash}`}

// 砂漠のラクダ。続くほどバテる
function tank(s){
 const l=L(s.n),sk=SK[l],dk='#b9743a',st=`stroke="${INK}" stroke-width="7" stroke-linejoin="round"`,ln=`fill="none" stroke="${INK}" stroke-linecap="round" stroke-linejoin="round"`,sc=l>2?'#f4512c':'#ff7a33';
 const sun=`<g transform="translate(392 92) scale(${[.95,1,1.06,1.12,1.18][l]})"><g class="spin">${Array.from({length:12},(_,i)=>`<rect x="-6" y="-72" width="12" height="20" rx="6" fill="${sc}" transform="rotate(${i*30})"/>`).join('')}</g><circle r="44" fill="${sc}"/><g transform="translate(-27 -14) scale(.9)">${face(1,INK,'#ffb08a')}</g></g>`;
 const leg=(x,c)=>`<path d="M${x-19} 400V482q0 14 14 14h16q14 0 14-14V400z" fill="${c}" ${st}/><path d="M${x-17} 478h40" stroke="${INK}" stroke-width="5"/>`;
 const body='M122 372Q118 322 166 312Q196 304 206 262Q220 200 256 200Q292 200 306 262Q316 304 344 314Q386 326 386 372Q386 436 326 436H182Q122 436 122 372z';
 const heat=[[190,150],[300,160],[60,120]].map(([x,b],i)=>`<path class="heat" style="animation-delay:-${i}s" d="M${x} ${b+14}q-12-14 0-28t0-28" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`).join('');
 const wilt=l>2,cg=wilt?'#a9a24a':'#7da84e',cac=`<g transform="translate(${wilt?424:434} 500) rotate(${wilt?10:0})"><path d="M-14-34h-14v-22M14-46h12v-20" ${ln} stroke-width="24"/><path d="M-14-34h-14v-22M14-46h12v-20" fill="none" stroke="${cg}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><rect x="-20" y="-96" width="40" height="98" rx="20" fill="${cg}" stroke="${INK}" stroke-width="6"/><g transform="translate(-14 -66) scale(.47)">${face(Math.max(2,Math.min(l,3)),INK)}</g></g>`;
 // ひび割れた地面と、干からびた魚の骨
 const crack=`<path d="M20 512l34-12 26 14 40-10 22 16M80 514l-8 18M250 510l30 12 36-10 28 14 44-8M316 512l-6-16M344 526l8 12M170 530l34-8 24 10" ${ln} stroke="#b8742c" stroke-width="5" opacity=".75"/>`.replace(`stroke="${INK}"`,'');
 const fish=(w,c)=>`<path d="M26 0H92M42-13V13M56-15V15M70-12V12M92 0l16-12M92 0l16 12" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`;
 const bone=`<g transform="translate(24 484) rotate(-8) scale(.82)">${fish(15,INK)}${fish(6,'#fff')}<path d="M32-17Q4-18-10 0Q4 18 32 17Q26 0 32-17z" fill="#fff" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/><path d="M6-6l8 8M14-6l-8 8" ${ln} stroke-width="4"/></g>`;
 const weed=`<g class="weed"><g class="roll"><circle r="21" fill="#c98a45" ${st.replace('7','5')}/><path d="M-14-6Q0-20 12-8T4 12T-12 4T2-6T8 6M-18 6Q-4 20 14 12" fill="none" stroke="#7a4a22" stroke-width="3.6" stroke-linecap="round"/></g></g>`;
 $('tank').innerHTML=`<g fill="${INK}">${sun}
 <ellipse cx="250" cy="500" rx="172" ry="17" fill="#d98f3c"/>${crack}
 <path d="M376 356q34 8 28 62" fill="none" stroke="${INK}" stroke-width="9" stroke-linecap="round"/><path d="M404 414l-9 24h17z" fill="#8a4b2a" ${st}/>
 ${leg(184,dk)}${leg(312,dk)}
 <path d="${body}" fill="${sk}" ${st}/><path d="M221 236Q222 194 240 199Q246 182 258 192Q272 182 276 199Q292 198 291 236Q280 226 272 238Q264 226 256 238Q247 226 239 238Q231 227 221 236z" fill="#8a4b2a" ${st}/>
 ${leg(152,sk)}${leg(350,sk)}<path d="M136 400h32M334 400h32" stroke="${sk}" stroke-width="13"/>
 ${heat}<g class="bob"><path d="M140 384Q82 390 86 300V262" fill="none" stroke="${INK}" stroke-width="58" stroke-linecap="round"/><path d="M146 383Q82 390 86 300V262" fill="none" stroke="${sk}" stroke-width="44" stroke-linecap="round"/><g transform="translate(91 232) scale(1.08)">${head(l)}</g></g>${cac}${bone}${weed}</g>`}

const SAY=['いまは出てない','カサカサ！','カッサカサ！','カラカラ！','カラッカラ！！'];
function show(id,save){
 const s=D.st.find(x=>x.id===id);if(!s)return;cur=id;$('place').value=id;
 for(const b of document.querySelectorAll('.t'))b.setAttribute('aria-pressed',b.dataset.id===id);
 const rk=`${s.rank.toLocaleString()}位${s.tie?'タイ':''}`,left=s.max[0]-s.n,sp=t=>`${ymd(t[1])}〜${t[1].slice(0,4)===t[2].slice(0,4)?md(t[2]):ymd(t[2])}`;
 $('num').textContent=$('num').dataset.n=s.n;$('hero').className=s.n?'on':'';$('unit').textContent='日連続';$('say').textContent=SAY[L(s.n)];
 $('sub').textContent=s.n?`${md(s.cur)}から、乾燥注意報が出っぱなし`:s.wet?`最後は${md(s.last)}まで${s.season?`。${md(D.season)}からは合計${s.season}日`:''}`:'乾燥注意報は、今日解除されたよ';
 $('rk').textContent=s.n?(left<0?'歴代1位、更新中！！':left===0?'歴代1位に並んだ！！':`歴代 ${rk}`):`歴代1位は ${s.max[0]}日連続`;
 $('rk2').textContent=s.n?(left>0?`1位は${s.max[0]}日連続（${ymd(s.max[1])}から）。あと${left}日で並ぶ`:`これまでの1位は${s.max[0]}日連続（${ymd(s.max[1])}から）`):sp(s.max);
 $('share').href='https://twitter.com/intent/tweet?text='+encodeURIComponent((s.n?`${s.label}、乾燥注意報が${s.n}日連続！${left<=0?'歴代1位！！':`歴代${rk}（1位は${s.max[0]}日）`}`:`${s.label}の乾燥注意報、いまは出てない。最長記録は${s.max[0]}日連続！`)+'\n#空気乾きすぎ'+(LIVE?`\n${location.origin}/${s.slug}/?${D.today.replace(/-/g,'')}-${s.n}`:''));
 tank(s);
 // 歴代トップ10に、いまの連続を差し込む
 const M=Math.max(s.max[0],s.n),list=s.top.map(t=>({n:t[0],k:1+s.top.filter(u=>u[0]>t[0]).length+(s.n>t[0]?1:0),t:sp(t)}));
 if(s.n)list.push({n:s.n,k:s.rank,t:'いま継続中！',me:1});list.sort((a,b)=>b.n-a.n||(a.me?1:0)-(b.me?1:0));
 $('th').textContent=`${s.label}の歴代トップ10`;$('about').textContent=s.about;
 $('top').innerHTML=list.map(o=>row(o.k>999?'':o.k,o.n/M*100,`<b>${o.n}日</b>${o.t}${o.me&&o.k>999?`（${o.k.toLocaleString()}位）`:''}`,o.me?'me':'')).join('');
 $('cal').innerHTML=s.days.map(([d,on],i)=>`<div title="${d} 乾燥注意報${on?'あり':'なし'}"><svg viewBox="0 0 44 44" aria-hidden="true">${on?`<g transform="translate(22 22)">${Array.from({length:8},(_,k)=>`<rect x="-2.6" y="-21" width="5.2" height="8" rx="2.6" fill="#f06a22" transform="rotate(${k*45})"/>`).join('')}<circle r="13" fill="#f06a22"/><g transform="translate(-10.5 -6) scale(.35)">${face(2,INK,'#ffb08a')}</g></g>`:`<circle cx="22" cy="22" r="6" fill="#ecd3a6"/>`}</svg>${i===s.days.length-1?'今日':i===0||d.endsWith('-01')?md(d):+d.slice(8)}</div>`).join('');
 if(save){try{localStorage.setItem('kawakisugi-place',id)}catch(e){}
  if(LIVE){history.replaceState(null,'',`/${s.slug}/`);document.title=`${s.full}の乾燥注意報は今日で何日連続？歴代何位？｜空気乾きすぎ`;document.querySelector('h1').textContent=`${s.full}の乾燥注意報は今日で何日連続？`}else history.replaceState(null,'','#s'+id)}}

const fromHash=()=>{const m=location.hash.match(/^#s(\d{6})$/);return m&&P[m[1]]?m[1]:null};
async function boot(){
 D=await(await fetch(ROOT+'data.json',{cache:'no-cache'})).json();D.st=D.st.filter(s=>P[s.id]);D.st.forEach(prep);
 const by=id=>D.st.find(s=>s.id===id),mp=D.st.filter(s=>P[s.id][1]),ex=ORDX.map(by).filter(Boolean);
 mp.sort((a,b)=>P[a.id][2]-P[b.id][2]||P[a.id][1]-P[b.id][1]);
 $('map').innerHTML=mp.map(tile).join('');$('ex').innerHTML=ex.map(tile).join('');
 const op=s=>`<option value="${s.id}">${s.label}</option>`;$('place').innerHTML=ORD.map(by).filter(Boolean).map(op).join('')+`<optgroup label="ほかの街">${ORDX.map(by).filter(Boolean).map(op).join('')}</optgroup>`;
 $('key').innerHTML=['出てない','1〜2日','3〜6日','7〜13日','14日以上'].map((t,i)=>`<li><span class="l${i}">${fsvg(i)}</span>${t}</li>`).join('');
 $('cnt').innerHTML=(c=>c?`${D.st.length}の街のうち<b>${c}</b>に乾燥注意報`:'いまはどの街にも出てない')(D.st.filter(s=>s.n).length);
 const now=D.st.filter(s=>s.n).sort((a,b)=>b.n-a.n),top=now.slice(0,10),se=D.st.filter(s=>s.season).sort((a,b)=>b.season-a.season),st=se.slice(0,10);
 if(top.length)$('now').innerHTML=top.map(s=>row(1+now.filter(u=>u.n>s.n).length,s.n/top[0].n*100,`<b>${s.n}日</b>${s.label}（この街で歴代${s.rank.toLocaleString()}位${s.tie?'タイ':''}）`)).join('');
 else{$('nh').textContent='この冬、よく乾いてる街';$('now').innerHTML=st.map(s=>row(1+se.filter(u=>u.season>s.season).length,s.season/st[0].season*100,`<b>${s.season}日</b>${s.label}`)).join('');$('nn').textContent=`いまは全国どこにも乾燥注意報が出ていないので、${md(D.season)}から乾燥注意報が出た日の合計を並べてるよ。`}
 const all=D.st.flatMap(s=>[...s.top.map(t=>[...t,s.label]),...(s.n?[[s.n,s.cur,null,s.label]]:[])]).sort((a,b)=>b[0]-a[0]||(a[1]<b[1]?-1:1)),a10=all.slice(0,10);
 $('all').innerHTML=a10.map(t=>row(1+all.filter(u=>u[0]>t[0]).length,t[0]/a10[0][0]*100,`<b>${t[0]}日</b>${t[3]}　${ymd(t[1])}から${t[2]?'':'（継続中！）'}`)).join('');
 $('clock').textContent=`${md(D.today)} ${D.clock}に確認`;
 const old=Date.now()-Date.parse(`${D.today}T${D.clock}:00+09:00`);
 if(old>26*36e5){$('late').hidden=false;$('late').textContent=`データの更新が止まってるみたい。いま見えてるのは${md(D.today)}時点の数字だよ。`}
 let saved=null;try{saved=localStorage.getItem('kawakisugi-place')}catch(e){}
 show(fromHash()||START||(by(saved)?saved:null)||'130010'); // 初期表示は東京
 document.addEventListener('click',e=>{const a=e.target.closest('#towns a,.logo');if(a&&!LIVE)e.preventDefault();const b=e.target.closest('.t')||(LIVE?null:e.target.closest('#towns a'));if(b){show(b.dataset.id,1);scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});
 $('place').addEventListener('change',e=>show(e.target.value,1));
 addEventListener('hashchange',()=>{const h=fromHash();if(h)show(h)})}
boot().catch(e=>{$('say').textContent='データを読めなかった…';$('sub').textContent='少し待ってから、もう一度開いてみてね。';console.error(e)});
}
