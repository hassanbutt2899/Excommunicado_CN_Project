<script setup>
import {TriangleAlert} from '@lucide/vue';
defineProps({message:String});
defineEmits(['retry']);
</script>
<template><div v-if="message" class="alert error" role="alert"><TriangleAlert :size="18"/><span>{{message}}</span><button class="ghost" @click="$emit('retry')">Retry</button></div></template>
