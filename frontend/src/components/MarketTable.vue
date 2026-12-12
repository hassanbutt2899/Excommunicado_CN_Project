<script setup>
import Skeleton from './Skeleton.vue';
import {usd} from '../format.js';
defineProps({coins:Array,loading:Boolean});
</script>
<template>
<section class="panel">
  <div class="sectionhead"><div><h2>Market overview</h2><p class="muted">Current prices from the simulator database</p></div><span class="tag">{{coins.length}} ASSETS</span></div>
  <Skeleton v-if="loading&&!coins.length"/>
  <div v-else class="scroll tall"><table><thead><tr><th>Asset</th><th>Symbol</th><th>Price (USD)</th></tr></thead><tbody><tr v-for="c in coins" :key="c.crypto_id"><td><span class="coin inline">{{c.symbol[0]}}</span> {{c.name}}</td><td>{{c.symbol}}</td><td>{{c.price_usd==null?'Unavailable':usd(Number(c.price_usd))}}</td></tr></tbody></table></div>
</section>
</template>
