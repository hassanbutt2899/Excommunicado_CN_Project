<script setup>
defineProps({icon:[Object,Function],label:String,value:[String,Number],hint:String,loading:Boolean});
</script>
<template>
<section class="panel stat"><span class="staticon"><component :is="icon" :size="19"/></span><div class="kicker">{{label}}</div>
<div v-if="loading" class="skeleton"><i></i></div><h2 v-else>{{value}}</h2><p class="muted">{{hint}}</p></section>
</template>
