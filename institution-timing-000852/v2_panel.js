<script>
(function(){
  var V=window.__V2__; if(!V) return;
  function $(id){return document.getElementById(id);}
  function f2(x,d){ if(x===null||x===undefined||isNaN(x)) return '—'; return Number(x).toFixed(d===undefined?2:d); }
  function pf(x,d){ if(x===null||x===undefined||isNaN(x)) return '—'; return (x>0?'+':'')+Number(x).toFixed(d===undefined?2:d)+'%'; }
  var N=V.dates.length;
  $('v2AsOf').textContent=V.asof; $('v2SignalAsOf').textContent=V.signal_asof;
  var m=V.metrics[0];
  var ks=[['累计收益',f2(m.total,2)+'%'],['年化收益',f2(m.ann,2)+'%'],['年化波动',f2(m.vol,2)+'%'],['最大回撤',f2(m.mdd,2)+'%'],['夏普',f2(m.sharpe,3)],['卡玛',f2(m.calmar,3)]];
  $('v2Kpis').innerHTML=ks.map(function(k){return '<div class="kpi"><div class="label">'+k[0]+'</div><div class="value">'+k[1]+'</div></div>';}).join('');
  var zLast='—';
  var si=V.dates.indexOf(V.sigdate); if(si>=0 && V.z[si]!==null) zLast=f2(V.z[si],2);
  $('v2StatusLine').innerHTML='<b>新版已并入。</b> 最新推断信号 <b>'+V.signal_asof+'</b>：w=<b>'+f2(V.w[N-1],0)+'%</b>，wv='+f2(V.wv[N-1],0)+'%，E='+V.E[N-1]+'，temp='+f2(V.temp[N-1],1)+'。<br>官方原版最后确认 <b>'+V.sigdate+'</b>。风险资产：招商中证1000指数增强A（004194）｜稳健资产：银华日利（511880）。<br>2026-12-08 之后为推断：温度用 Wind PE/PB 1250 日滚动分位重建；z 原文未披露，E 沿用最后官方状态 0。换手率 z 最后可用值：'+zLast+'（'+V.sigdate+'）。';
  $('v2DecisionDate').textContent='信号日 '+V.signal_asof+'（推断）';
  $('v2DecTemp').textContent=f2(V.temp[N-1],1);
  $('v2DecWv').textContent=f2(V.wv[N-1],0)+'%';
  $('v2DecE').textContent=String(V.E[N-1]);
  $('v2DecZ').textContent='—（最后 '+zLast+'）';
  $('v2DecW').textContent=f2(V.w[N-1],0)+'%';
  // probe
  var pr=$('v2ProbeRange'); pr.max=N-1; pr.value=N-1; var pi=N-1;
  function renderProbe(){
    var i=pi; $('v2ProbeDate').textContent=V.dates[i];
    var ch=(i>0)?(V.new_nav[i]/V.new_nav[i-1]-1)*100:null;
    var changed=(i>0&&Math.abs(V.w[i]-V.w[i-1])>0.01);
    $('v2ProbeChange').innerHTML=(i===0?'起始日':(changed?'◎ 当日调仓：'+f2(V.w[i-1],0)+'% → '+f2(V.w[i],0)+'%':'— 当日无调仓'))+(ch===null?'':' · 当日策略涨跌 '+pf(ch,2));
    var items=[['估值温度',f2(V.temp[i],1)],['底仓 wv',f2(V.wv[i],0)+'%'],['换手率 z',f2(V.z[i],2)],['趋势 E',String(V.E[i])],['目标 w',f2(V.w[i],0)+'%'],['实际权重 wa',f2(V.wa[i],2)+'%'],['新版净值',f2(V.new_nav[i],4)],['策略涨跌',ch===null?'—':pf(ch,2)]];
    $('v2ProbeReadout').innerHTML=items.map(function(it){return '<div class="pr"><div class="k">'+it[0]+'</div><div class="v">'+it[1]+'</div></div>';}).join('');
  }
  pr.addEventListener('input',function(){pi=+pr.value;renderProbe();});
  $('v2Prev').addEventListener('click',function(){if(pi>0)pi--;pr.value=pi;renderProbe();});
  $('v2Next').addEventListener('click',function(){if(pi<N-1)pi++;pr.value=pi;renderProbe();});
  renderProbe();
  // tables
  var yh=''; V.years.forEach(function(r){
    var ex=Number(r[5])-Number(r[7]);
    yh+='<tr><td>'+r[0]+'</td><td class="num">'+pf(r[1],2)+'</td><td class="num">'+pf(r[5],2)+'</td><td class="num">'+pf(r[6],2)+'</td><td class="num">'+pf(r[7],2)+'</td><td class="num">'+pf(ex,2)+'</td><td class="num">'+pf(r[8],2)+'</td></tr>';
  }); $('v2YearBody').innerHTML=yh;
  var mh=''; V.metrics.forEach(function(x){
    mh+='<tr><td>'+x.name+'</td><td class="num">'+f2(x.total,2)+'%</td><td class="num">'+f2(x.ann,2)+'%</td><td class="num">'+f2(x.vol,2)+'%</td><td class="num">'+f2(x.mdd,2)+'%</td><td class="num">'+f2(x.sharpe,3)+'</td><td class="num">'+f2(x.calmar,3)+'</td><td>'+V.dates[x.dd_peak]+' → '+V.dates[x.dd_trough]+'</td></tr>';
  }); $('v2MetricsBody').innerHTML=mh;
  var th=''; V.top10.forEach(function(x){th+='<tr><td class="num">'+x.rank+'</td><td>'+x.date+'</td><td class="num">'+f2(x.ret,2)+'%</td><td class="num">'+f2(x.share,2)+'%</td><td class="num">'+f2(x.weight,1)+'%</td></tr>';}); $('v2Top10Body').innerHTML=th;
  $('v2StatusBody').innerHTML='<tr><td>数据截至</td><td>'+V.asof+'</td></tr>'+'<tr><td>最新推断信号</td><td>'+V.signal_asof+' ｜ w='+f2(V.w[N-1],0)+'% ｜ wv='+f2(V.wv[N-1],0)+'% ｜ E='+V.E[N-1]+' ｜ temp='+f2(V.temp[N-1],1)+'</td></tr>'+'<tr><td>官方原版最后确认</td><td>'+V.sigdate+' ｜ 官方 z='+zLast+'</td></tr>'+'<tr><td>最大回撤</td><td>'+f2(V.ddinfo.mdd,2)+'%（'+V.ddinfo.peak+' → '+V.ddinfo.trough+'）</td></tr>'+'<tr><td>旧版原始信号是否改动</td><td>未动。机构原数据 2026-12-07 之后没有官方新值。</td></tr>';

  // areas from E
  var areas=[], st=-1;
  for(var i=0;i<N;i++){ if(V.E[i]===1&&st<0) st=i; if(V.E[i]===0&&st>=0){areas.push([{xAxis:V.dates[st]},{xAxis:V.dates[i-1]}]); st=-1;} }
  if(st>=0) areas.push([{xAxis:V.dates[st]},{xAxis:V.dates[N-1]}]);

  // nav chart
  var nv=V.new_nav, fund=V.fund.map(function(x){return x/V.fund[0];}), etf=V.etf.map(function(x){return x/V.etf[0];});
  var peak=-Infinity, ddd=[]; for(var i=0;i<N;i++){peak=Math.max(peak,nv[i]);ddd.push(+(((nv[i]/peak-1)*100).toFixed(3)));}
  var navChart=echarts.init($('v2NavChart'));
  navChart.setOption({
    animation:false,
    tooltip:{trigger:'axis',confine:true,backgroundColor:'rgba(15,23,42,.93)',borderWidth:0,textStyle:{color:'#e2ecf7',fontSize:12},formatter:function(ps){var i=ps[0].dataIndex;var s='<b>'+V.dates[i]+'</b>';ps.forEach(function(p){s+='<br>'+p.marker+p.seriesName+': <b>'+Number(p.value).toFixed(4)+'</b>';});return s;}},
    legend:{top:0,left:64,itemWidth:18,itemHeight:3,textStyle:{fontSize:11,color:'#334155'},data:['新版策略','004194 100%','511880 100%']},
    grid:[{left:64,right:24,top:40,height:310},{left:64,right:24,top:385,height:110}],
    xAxis:[{type:'category',data:V.dates,boundaryGap:false,axisLabel:{show:false},axisLine:{lineStyle:{color:'#cbd5e1'}},axisTick:{show:false}},{type:'category',data:V.dates,boundaryGap:false,axisLabel:{fontSize:10,color:'#64748b',hideOverlap:true,formatter:function(v){return v.slice(0,7);}},axisLine:{lineStyle:{color:'#cbd5e1'}},axisTick:{show:false}}],
    yAxis:[{type:'value',scale:true,axisLabel:{fontSize:10,color:'#64748b'},splitLine:{lineStyle:{color:'#eef2f7'}}},{type:'value',max:0,axisLabel:{fontSize:10,color:'#64748b',formatter:'{value}%'},splitLine:{show:false}}],
    dataZoom:[{type:'inside',xAxisIndex:[0,1]},{type:'slider',xAxisIndex:[0,1],bottom:2,height:18,showDetail:false}],
    series:[
      {name:'新版策略',type:'line',data:nv,showSymbol:false,lineStyle:{color:'#c0392b',width:2.3},itemStyle:{color:'#c0392b'},z:5},
      {name:'004194 100%',type:'line',data:fund,showSymbol:false,lineStyle:{color:'#e08a1e',width:1.3},itemStyle:{color:'#e08a1e'},z:4},
      {name:'511880 100%',type:'line',data:etf,showSymbol:false,lineStyle:{color:'#16855b',width:1.2},itemStyle:{color:'#16855b'},z:3},
      {name:'回撤',type:'line',xAxisIndex:1,yAxisIndex:1,data:ddd,showSymbol:false,lineStyle:{color:'#13805a',width:1.2},areaStyle:{color:'rgba(19,128,90,.12)'},z:2}
    ]
  });

  // weight chart
  var weightChart=echarts.init($('v2WeightChart'));
  weightChart.setOption({
    animation:false,
    tooltip:{trigger:'axis',confine:true,backgroundColor:'rgba(15,23,42,.93)',borderWidth:0,textStyle:{color:'#e2ecf7',fontSize:12},formatter:function(ps){var i=ps[0].dataIndex;var s='<b>'+V.dates[i]+'</b>';ps.forEach(function(p){s+='<br>'+p.marker+p.seriesName+': <b>'+f2(p.value,1)+'%</b>';});s+='<br><span style="opacity:.8">温度 '+f2(V.temp[i],1)+' · z '+f2(V.z[i],2)+' · E '+V.E[i]+'</span>';return s;}},
    legend:{top:0,left:64,itemWidth:18,itemHeight:3,textStyle:{fontSize:11,color:'#334155'},data:['估值目标 wv','目标仓位 w','实际权重 wa（漂移）']},
    grid:{left:64,right:24,top:38,bottom:28},
    xAxis:{type:'category',data:V.dates,boundaryGap:false,axisLabel:{fontSize:10,color:'#64748b',hideOverlap:true,formatter:function(v){return v.slice(0,7);}},axisLine:{lineStyle:{color:'#cbd5e1'}},axisTick:{show:false}},
    yAxis:{type:'value',min:-2,max:102,axisLabel:{fontSize:10,color:'#64748b',formatter:'{value}%'},splitLine:{lineStyle:{color:'#eef2f7'}}},
    dataZoom:[{type:'inside'}],
    series:[
      {name:'估值目标 wv',type:'line',step:'end',data:V.wv,showSymbol:false,lineStyle:{color:'#2f6fb3',width:1.5,type:'dashed'},itemStyle:{color:'#2f6fb3'},z:3},
      {name:'目标仓位 w',type:'line',step:'end',data:V.w,showSymbol:false,lineStyle:{color:'#e08a1e',width:2.2},itemStyle:{color:'#e08a1e'},z:4,markArea:{silent:true,itemStyle:{color:'rgba(192,57,43,.065)'},label:{show:false},data:areas}},
      {name:'实际权重 wa（漂移）',type:'line',data:V.wa,showSymbol:false,lineStyle:{color:'#8494a6',width:1.0},itemStyle:{color:'#8494a6'},z:2}
    ]
  });

  // signal chart: z (until sigdate) + temp
  var zOn=V.z.map(function(v,i){return (v!==null&&V.E[i]===1)?v:null;});
  var zOff=V.z.map(function(v,i){return (v!==null&&V.E[i]===0)?v:null;});
  var sigChart=echarts.init($('v2SignalChart'));
  sigChart.setOption({
    animation:false,
    tooltip:{trigger:'axis',confine:true,backgroundColor:'rgba(15,23,42,.93)',borderWidth:0,textStyle:{color:'#e2ecf7',fontSize:12},formatter:function(ps){var i=ps[0].dataIndex;return '<b>'+V.dates[i]+'</b><br>换手率 z <b>'+f2(V.z[i],3)+'</b> · E '+V.E[i]+'<br>温度 <b>'+f2(V.temp[i],1)+'</b> · wv '+f2(V.wv[i],0)+'% · w '+f2(V.w[i],0)+'%';}},
    legend:{top:0,left:64,itemWidth:18,itemHeight:3,textStyle:{fontSize:11,color:'#334155'},data:['z（E=1）','z（E=0）','估值温度（重建）']},
    grid:[{left:64,right:24,top:38,height:258},{left:64,right:24,top:340,height:120}],
    xAxis:[{type:'category',data:V.dates,boundaryGap:false,axisLabel:{show:false},axisLine:{lineStyle:{color:'#cbd5e1'}},axisTick:{show:false}},{type:'category',data:V.dates,boundaryGap:false,axisLabel:{fontSize:10,color:'#64748b',hideOverlap:true,formatter:function(v){return v.slice(0,7);}},axisLine:{lineStyle:{color:'#cbd5e1'}},axisTick:{show:false}}],
    yAxis:[{type:'value',name:'换手率 z',nameTextStyle:{fontSize:10,color:'#64748b'},axisLabel:{fontSize:10,color:'#64748b'},splitLine:{lineStyle:{color:'#eef2f7'}}},{type:'value',min:0,max:100,name:'估值温度',nameTextStyle:{fontSize:10,color:'#64748b'},axisLabel:{fontSize:10,color:'#64748b'},splitLine:{lineStyle:{color:'#eef2f7'}}}],
    dataZoom:[{type:'inside',xAxisIndex:[0,1]},{type:'slider',xAxisIndex:[0,1],bottom:4,height:18,showDetail:false}],
    series:[
      {name:'z（E=1）',type:'line',data:zOn,showSymbol:false,connectNulls:false,lineStyle:{color:'#c0392b',width:1.7},itemStyle:{color:'#c0392b'},z:4,
       markArea:{silent:true,itemStyle:{color:'rgba(192,57,43,.045)'},label:{show:false},data:areas},
       markLine:{silent:true,symbol:'none',label:{fontSize:10},data:[{yAxis:1.2,lineStyle:{color:'#c0392b',type:'dashed'},label:{formatter:'1.2 → E=1',color:'#c0392b',position:'insideEndTop'}},{yAxis:-1.7,lineStyle:{color:'#16855b',type:'dashed'},label:{formatter:'−1.7 → E=0',color:'#16855b',position:'insideEndBottom'}}]}},
      {name:'z（E=0）',type:'line',data:zOff,showSymbol:false,connectNulls:false,lineStyle:{color:'#8393a4',width:1.0},itemStyle:{color:'#8393a4'},z:3},
      {name:'估值温度（重建）',type:'line',xAxisIndex:1,yAxisIndex:1,data:V.temp,showSymbol:false,lineStyle:{color:'#6f42c1',width:1.7},itemStyle:{color:'#6f42c1'},areaStyle:{color:'rgba(111,66,193,.08)'},z:3,
       markArea:{silent:true,itemStyle:{color:'rgba(224,138,30,.10)'},label:{show:true,fontSize:9,color:'#a16c16'},data:[[{xAxis:V.sigdate, name:'12-08 起推断'},{xAxis:V.asof}]]}}
    ]
  });
  window.addEventListener('resize',function(){navChart.resize();weightChart.resize();sigChart.resize();});
})();
</script>