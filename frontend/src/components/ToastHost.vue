<script setup>
import {CircleCheck,CircleAlert,X} from '@lucide/vue';
import {toasts,dismiss} from '../store.js';
</script>
<template>
<div class="toasts" aria-live="polite">
  <TransitionGroup name="toast">
    <div v-for="t in toasts" :key="t.id" :class="['toast',t.type]" role="status">
      <component :is="t.type==='error'?CircleAlert:CircleCheck" :size="18"/>
      <span>{{t.message}}</span>
      <button class="iconbtn" aria-label="Dismiss" @click="dismiss(t.id)"><X :size="15"/></button>
    </div>
  </TransitionGroup>
</div>
</template>
