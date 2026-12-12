<script setup>
import {ref,computed,watch} from 'vue';
import Skeleton from './Skeleton.vue';
import {call} from '../store.js';
import {usd} from '../format.js';
const props=defineProps({coins:{type:Array,required:true}});
const chosen=ref(null),history=ref([]),loading=ref(false),error=ref('');
watch(()=>props.coins,list=>{if(!chosen.value&&list.length)chosen.value=list[0].crypto_id},{immediate:true});
watch(chosen,async id=>{
  history.value=[];error.value='';if(!id)return;loading.value=true;
  try{const data=await call(`/crypto/${id}/prices`);if(chosen.value===id)history.value=data}
  catch(e){if(chosen.value===id)error.value=e.message}
  finally{if(chosen.value===id)loading.value=false}
},{immediate:true});
const points=computed(()=>{const v=history.value.map(p=>Number(p.price_usd)).filter(Number.isFinite);if(v.length<2)return '';const min=Math.min(...v),max=Math.max(...v);return v.map((n,i)=>`${i*600/(v.length-1)},${135-(n-min)/(max-min||1)*115}`).join(' ')});
</script>
<template>
<section class="panel chartpanel">
  <div class="sectionhead"><div><div class="kicker">MARKET INTELLIGENCE</div><h2>Price history</h2><p class="muted">Actual simulator price records · USD</p></div>
    <select v-model="chosen" aria-label="Chart asset"><option v-for="c in coins" :key="c.crypto_id" :value="c.crypto_id">{{c.symbol}}</option></select></div>
  <Skeleton v-if="loading" :rows="3"/>
  <div v-else-if="points" class="chartbody"><svg viewBox="0 0 600 150" preserveAspectRatio="none" role="img" aria-label="Historical price trend"><defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--accent);stop-opacity:.25"/><stop offset="1" style="stop-color:var(--accent);stop-opacity:0"/></linearGradient></defs><path d="M0 30H600 M0 75H600 M0 120H600" stroke="#ffffff18" stroke-dasharray="4 6"/><polygon :points="'0,150 '+points+' 600,150'" fill="url(#area)"/><polyline :points="points" fill="none" style="stroke:var(--accent)" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg></div>
  <p v-else class="empty">{{error||'Not enough price records to display a chart.'}}</p>
  <div class="chartfoot"><span>{{history.length}} recorded prices</span><span>{{history.length?usd(Number(history[history.length-1].price_usd)):'—'}}</span></div>
</section>
</template>
