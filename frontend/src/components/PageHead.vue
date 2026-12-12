<script setup>
defineProps({kicker:String,title:String,text:String});
</script>
<template>
<div class="heading"><div><div class="kicker">{{kicker}}</div><h1>{{title}}</h1><p class="muted">{{text}}</p></div><div class="headactions"><slot/></div></div>
</template>
