<script setup>
defineProps({rows:{type:Number,default:4}});
</script>
<template><div class="skeleton" aria-busy="true" aria-label="Loading"><i v-for="n in rows" :key="n"></i></div></template>
