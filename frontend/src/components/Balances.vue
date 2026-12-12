<script setup>
import {ref,computed} from 'vue';
import Skeleton from './Skeleton.vue';
import {qty} from '../format.js';
const props=defineProps({title:String,text:String,rows:Array,coins:Array,loading:Boolean,empty:String});
const all=ref(false);
const coin=id=>props.coins.find(c=>c.crypto_id===id)?.symbol||'#'+id;
const shown=computed(()=>all.value?props.rows:props.rows.filter(r=>Number(r.amount)>0));
</script>
<template>
<section class="panel">
  <div class="sectionhead"><div><h2>{{title}}</h2><p class="muted">{{text}}</p></div><button v-if="rows.length" class="ghost small" @click="all=!all">{{all?'Hide zero':'Show all'}}</button></div>
  <Skeleton v-if="loading&&!rows.length"/>
  <div v-else class="assetlist">
    <div v-for="b in shown" :key="b.crypto_id" class="asset"><span class="coin">{{coin(b.crypto_id).slice(0,1)}}</span><div><b>{{coin(b.crypto_id)}}</b><small v-if="b.is_frozen" class="frozen">Frozen</small></div><strong>{{qty(b.amount)}}</strong></div>
    <p v-if="!shown.length" class="muted">{{empty}}</p>
  </div>
</section>
</template>
