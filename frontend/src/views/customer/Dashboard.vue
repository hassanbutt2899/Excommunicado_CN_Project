<script setup>
import {computed} from 'vue';
import {Coins,ReceiptText,RefreshCw,ArrowUpRight} from '@lucide/vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Stat from '../../components/Stat.vue';
import WalletCard from '../../components/WalletCard.vue';
import PriceChart from '../../components/PriceChart.vue';
import TradeForm from '../../components/TradeForm.vue';
import Balances from '../../components/Balances.vue';
import MarketTable from '../../components/MarketTable.vue';
import {useData} from '../../load.js';
import {usd} from '../../format.js';
const {coins,wallet,balances,records,loading,error,reload}=useData({coins:'/crypto/',wallet:'/wallets/',balances:'/wallets/exchange/balances',records:'/transactions/'},{wallet:{}});
const total=computed(()=>balances.value.reduce((s,b)=>s+Number(b.amount)*Number(coins.value.find(c=>c.crypto_id===b.crypto_id)?.price_usd||0),0));
</script>
<template>
<div>
  <PageHead kicker="PRIVATE EXCHANGE / 01" title="Portfolio overview" text="Manage your simulated digital assets in one place.">
    <button class="ghost" :disabled="loading" @click="reload"><RefreshCw :size="15" :class="{spin:loading}"/> Refresh</button>
    <RouterLink class="primary" to="/trade">New transaction <ArrowUpRight :size="16"/></RouterLink>
  </PageHead>
  <ErrorBar :message="error" @retry="reload"/>
  <WalletCard :wallet="wallet" @changed="reload"/>
  <div class="metrics">
    <section class="hero"><div class="kicker">ESTIMATED EXCHANGE VALUE</div><div v-if="loading&&!balances.length" class="skeleton"><i></i></div><h2 v-else>{{error?'—':usd(total)}}</h2><p>USD equivalent · simulated prices</p><div class="herofoot"><span>EX / PORTFOLIO</span><span>◈</span></div></section>
    <Stat :icon="Coins" label="ASSETS AVAILABLE" :value="coins.length" hint="Listed on the exchange" :loading="loading&&!coins.length"/>
    <Stat :icon="ReceiptText" label="TRANSACTIONS" :value="records.length" hint="Stored records" :loading="loading&&!records.length"/>
  </div>
  <PriceChart :coins="coins"/>
  <div class="grid">
    <Balances title="Exchange balances" text="Assets held in your account" :rows="balances" :coins="coins" :loading="loading" empty="Nothing here yet. Deposit a simulated asset to start."/>
    <TradeForm :coins="coins" :connected="!!wallet.is_connected" @saved="reload"/>
  </div>
  <MarketTable :coins="coins" :loading="loading"/>
</div>
</template>
